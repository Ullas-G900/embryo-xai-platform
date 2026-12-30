import torch
import torch.nn as nn
import numpy as np
import cv2
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image
from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget

class SequenceGradCAMWrapper(nn.Module):
    """Wraps the CNN-LSTM so Grad-CAM can compute spatial gradients per time-step."""
    def __init__(self, cnn_lstm_model, full_sequence, target_frame_idx):
        super().__init__()
        self.model = cnn_lstm_model
        self.full_sequence = full_sequence
        self.target_frame_idx = target_frame_idx

    def forward(self, single_frame):
        seq_clone = self.full_sequence.clone()
        seq_clone[:, self.target_frame_idx, :, :, :] = single_frame
        return self.model(seq_clone)

def validate_embryo_sequence(raw_images_rgb: list[np.ndarray]) -> tuple[bool, str]:
    """
    Out-of-Distribution (OOD) Guardrail:
    Checks whether uploaded images match monochrome IVF microscopy characteristics
    (low color saturation).
    """
    high_sat_frames = 0
    for img_rgb in raw_images_rgb:
        img_uint8 = (img_rgb * 255).astype(np.uint8)
        hsv = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2HSV)
        mean_saturation = np.mean(hsv[:, :, 1])
        if mean_saturation > 30:
            high_sat_frames += 1

    if high_sat_frames >= 2:
        return False, (
            "Invalid Input Detected: Uploaded images contain high color saturation typical of "
            "screenshots or non-microscopy photos. Please upload valid grayscale/monochrome IVF embryo time-lapse frames."
        )
    return True, "Valid IVF Microscopy Sequence"

def generate_sequence_explanations(model, sequence_tensor, raw_images_rgb, device, conf_threshold=0.60):
    """
    Validates input images, runs CNN-LSTM inference, rejects low-confidence OOD inputs,
    and generates frame-by-frame Grad-CAM heatmaps.
    """
    is_valid, reason = validate_embryo_sequence(raw_images_rgb)
    if not is_valid:
        raise ValueError(reason)

    model.eval()
    sequence_tensor = sequence_tensor.to(device)

    with torch.no_grad():
        logits = model(sequence_tensor)
        probs = torch.softmax(logits, dim=1)[0]
        pred_idx = torch.argmax(probs).item()
        confidence = probs[pred_idx].item()

    if confidence < conf_threshold:
        raise ValueError(
            f"Low Confidence Rejection ({confidence*100:.2f}% < {conf_threshold*100:.0f}%): "
            "The uploaded sequence does not match known human embryo developmental morphology. "
            "Please verify that all 5 frames show a centered human embryo."
        )

    target_layers = [model.cnn_features[7][-1]]
    targets = [ClassifierOutputTarget(pred_idx)]
    heatmaps = []

    seq_len = sequence_tensor.size(1)
    for t in range(seq_len):
        wrapper = SequenceGradCAMWrapper(model, sequence_tensor, t)
        cam = GradCAM(model=wrapper, target_layers=target_layers)

        single_frame = sequence_tensor[:, t, :, :, :]
        grayscale_cam = cam(input_tensor=single_frame, targets=targets)[0, :]

        overlay = show_cam_on_image(raw_images_rgb[t], grayscale_cam, use_rgb=True)
        heatmaps.append(overlay)

    return pred_idx, confidence, probs.cpu().numpy(), heatmaps

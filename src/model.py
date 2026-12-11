import torch
import torch.nn as nn
import torchvision.models as models

class EmbryoCNNLSTM(nn.Module):
    def __init__(self, num_classes=3, hidden_size=256, num_layers=1):
        super().__init__()
        resnet = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
        self.cnn_features = nn.Sequential(*list(resnet.children())[:-1])
        self.feature_dim = resnet.fc.in_features

        self.lstm = nn.LSTM(
            input_size=self.feature_dim,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True
        )
        self.classifier = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(hidden_size, num_classes)
        )

    def forward(self, x):
        b, t, c, h, w = x.size()
        x = x.view(b * t, c, h, w)
        feats = self.cnn_features(x).view(b, t, self.feature_dim)
        lstm_out, _ = self.lstm(feats)
        return self.classifier(lstm_out[:, -1, :])

"""Offline MiDaS v2.1 Small graph. Layer names match the supplied state dictionary."""

import cv2
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


class Same(nn.Conv2d):
    """TF SAME padding for stride two on multiple-of-32 inputs."""

    def forward(self, x):
        p = self.kernel_size[0] // 2
        return super().forward(F.pad(x, (p - 1, p, p - 1, p)))


def norm(n):
    return nn.BatchNorm2d(n, eps=0.001)


class Block(nn.Module):
    def __init__(self, src, dst, kernel, stride, first=False):
        super().__init__()
        hidden = src if first else src * 6
        self.skip = stride == 1 and src == dst
        self.first = first
        self.conv_dw = (Same if stride == 2 else nn.Conv2d)(
            hidden,
            hidden,
            kernel,
            stride,
            padding=0 if stride == 2 else kernel // 2,
            groups=hidden,
            bias=False,
        )
        self.bn1 = norm(hidden)
        if first:
            self.conv_pw = nn.Conv2d(hidden, dst, 1, bias=False)
            self.bn2 = norm(dst)
        else:
            self.conv_pw = nn.Conv2d(src, hidden, 1, bias=False)
            self.bn2 = norm(hidden)
            self.conv_pwl = nn.Conv2d(hidden, dst, 1, bias=False)
            self.bn3 = norm(dst)

    def forward(self, x):
        if self.first:
            return self.bn2(self.conv_pw(F.relu6(self.bn1(self.conv_dw(x)))))
        out = F.relu6(self.bn1(self.conv_pw(x)))
        out = F.relu6(self.bn2(self.conv_dw(out)))
        out = self.bn3(self.conv_pwl(out))
        return out + x if self.skip else out


def stage(src, dst, kernel, count, stride=2):
    return nn.Sequential(
        Block(src, dst, kernel, stride), *(Block(dst, dst, kernel, 1) for _ in range(count - 1))
    )


class Residual(nn.Module):
    def __init__(self, channels):
        super().__init__()
        self.conv1 = nn.Conv2d(channels, channels, 3, padding=1)
        self.conv2 = nn.Conv2d(channels, channels, 3, padding=1)

    def forward(self, x):
        return x + self.conv2(F.relu(self.conv1(F.relu(x))))


class Fusion(nn.Module):
    def __init__(self, channels):
        super().__init__()
        self.resConfUnit1 = Residual(channels)
        self.resConfUnit2 = Residual(channels)
        self.out_conv = nn.Conv2d(channels, max(64, channels // 2), 1)

    def forward(self, skip, previous):
        x = skip if previous is None else previous + self.resConfUnit1(skip)
        return self.out_conv(
            F.interpolate(
                self.resConfUnit2(x), scale_factor=2, mode="bilinear", align_corners=True
            )
        )


class Small(nn.Module):
    def __init__(self):
        super().__init__()
        self.pretrained = nn.Module()
        self.pretrained.layer1 = nn.Sequential(
            Same(3, 32, 3, 2, bias=False),
            norm(32),
            nn.ReLU6(),
            nn.Sequential(Block(32, 24, 3, 1, first=True)),
            stage(24, 32, 3, 3),
        )
        self.pretrained.layer2 = nn.Sequential(stage(32, 48, 5, 3))
        self.pretrained.layer3 = nn.Sequential(stage(48, 96, 3, 5), stage(96, 136, 5, 5, 1))
        self.pretrained.layer4 = nn.Sequential(stage(136, 232, 5, 6), stage(232, 384, 3, 1, 1))
        self.scratch = nn.Module()
        for i, n in enumerate((32, 48, 136, 384), 1):
            channels = 32 * (2**i)
            setattr(
                self.scratch, f"layer{i}_rn", nn.Conv2d(n, channels, 3, padding=1, bias=False)
            )
            setattr(self.scratch, f"refinenet{i}", Fusion(channels))
        self.scratch.output_conv = nn.Sequential(
            nn.Conv2d(64, 32, 3, padding=1),
            nn.Upsample(scale_factor=2, mode="bilinear", align_corners=False),
            nn.Conv2d(32, 32, 3, padding=1),
            nn.ReLU(),
            nn.Conv2d(32, 1, 1),
            nn.ReLU(),
        )

    def forward(self, x):
        skips = []
        for i, layer in enumerate(self.pretrained.children(), 1):
            x = layer(x)
            skips.append(getattr(self.scratch, f"layer{i}_rn")(x))
        out = None
        for i in range(4, 0, -1):
            out = getattr(self.scratch, f"refinenet{i}")(skips[i - 1], out)
        return self.scratch.output_conv(out).squeeze(1)


def transform(rgb):
    h, w = rgb.shape[:2]
    size = tuple(max(1, round(v * 8 / max(w, h))) * 32 for v in (w, h))
    image = cv2.resize(rgb / 255.0, size, interpolation=cv2.INTER_CUBIC)
    normalized = (image - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    return torch.from_numpy(np.ascontiguousarray(normalized.transpose(2, 0, 1), dtype=np.float32))

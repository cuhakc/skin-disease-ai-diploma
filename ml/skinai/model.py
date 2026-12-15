"""Model factory: MobileNetV3-Large (ImageNet-pretrained, timm) [4], see docs/04 Decision 1."""

import timm
import torch.nn as nn

ARCH = "mobilenetv3_large_100.ra_in1k"


def build_model(num_classes: int, pretrained: bool = True) -> nn.Module:
    return timm.create_model(ARCH, pretrained=pretrained, num_classes=num_classes)

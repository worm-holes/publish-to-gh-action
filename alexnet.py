import torch
import torch.nn as nn
import torchvision.models as models


def AlexNet():
    model = models.alexnet(pretrained=True)
    model.load_state_dict(torch.load('model/alexnet-owt-4df8aa71.pth'))

    for parma in model.parameters():
        parma.requires_grad = False

    model.classifier = torch.nn.Sequential(nn.Dropout(),
                                           nn.Linear(256 * 6 * 6, 4096),
                                           nn.ReLU(inplace=True),
                                           nn.Dropout(),
                                           nn.Linear(4096, 4096),
                                           nn.ReLU(inplace=True),
                                           nn.Dropout(0.5),
                                           nn.Linear(4096, 1000),
                                           nn.ReLU(inplace=True),
                                           nn.Linear(1000, 6))

    return model

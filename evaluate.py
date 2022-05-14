import os
import torch
import argparse
import torchvision.transforms as transforms
from PIL import Image
from train import train

parser = argparse.ArgumentParser(description='predict')
parser.add_argument('--target', type=str,
                    default='./test/Homogeneous.png', help='Select pic to be predicted.')
args = parser.parse_args()


def embeding(img_path):
    transform = transforms.Compose([
        transforms.Resize(300),
        transforms.CenterCrop(300),
        transforms.RandomAffine(5),
        transforms.ToTensor(),
        transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))
    ])

    img = Image.open(img_path).convert("RGB")
    return transform(img)


if __name__ == "__main__":

    classes = ('Centromere', 'Golgi', 'Homogeneous',
               'NuMem', 'Nucleolar', 'Speckled')

    saved_model_path = './model/save.pt'

    if not os.path.exists(saved_model_path):
        train()

    model = torch.load(saved_model_path)
    torch.cuda.empty_cache()
    model = model.cuda()
    input = embeding(args.target).cuda()
    output = model(input.unsqueeze(0))
    predict = torch.max(output.data, 1)[1]
    print(classes[predict])

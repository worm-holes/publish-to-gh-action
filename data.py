import os
import csv
import torch
import shutil
import zipfile
import torch.utils.data
import torchvision.transforms as transforms
from torchvision.datasets import ImageFolder


def unzip_file(zip_src, dst_dir):
    r = zipfile.is_zipfile(zip_src)
    if r:
        fz = zipfile.ZipFile(zip_src, 'r')
        for file in fz.namelist():
            fz.extract(file, dst_dir)
    else:
        print('This is not zip')


def trans():
    file_path = ('./')
    change_train_path = (file_path + 'dataset/tra/')
    change_validation_path = (file_path + 'dataset/val/')
    change_test_path = (file_path + 'dataset/tes/')
    original_train_path = (file_path + 'data/training/')
    original_validation_path = (file_path + 'data/validation/')
    original_test_path = (file_path + 'data/test/')

    with open('gt_training.csv', "rt", encoding="utf-8") as csvfile:
        reader = csv.reader(csvfile)
        rows = [row for row in reader]
        for row in rows:
            if os.path.exists(original_train_path+row[0] + '.png'):
                full_path = original_train_path+row[0] + '.png'
                shutil.move(full_path, change_train_path + row[1] + '/')
            elif os.path.exists(original_validation_path+row[0] + '.png'):
                full_path = original_validation_path+row[0] + '.png'
                shutil.move(full_path, change_validation_path + row[1] + '/')
            elif os.path.exists(original_test_path+row[0] + '.png'):
                full_path = original_test_path+row[0] + '.png'
                shutil.move(full_path, change_test_path + row[1] + '/')
    print('finish trans')


def embeding(file_path):
    # dataset
    transform = transforms.Compose([
        transforms.Resize(300),
        transforms.CenterCrop(300),
        transforms.RandomAffine(5),
        transforms.ToTensor(),
        transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))
    ])

    inputSet = ImageFolder(file_path,  transform=transform)
    return torch.utils.data.DataLoader(inputSet, batch_size=4, shuffle=True, num_workers=2)


def prepare_data():
    if(not os.path.exists('./dataset')):
        unzip_file('./dataset.zip', './')

    trans()

    trainLoader = embeding('./dataset/tra')
    validLoader = embeding('./dataset/val')
    testLoader = embeding('./dataset/tes')

    return trainLoader, validLoader, testLoader

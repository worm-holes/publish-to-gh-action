# HEp-2_cell_classification

Classifying Cell Images Using Deep Learning Models

[![license](https://img.shields.io/github/license/george-chou/HEp-2_cell_classification.svg)](https://github.com/george-chou/HEp-2_cell_classification/blob/master/LICENSE)
[![Python application](https://github.com/george-chou/HEp-2_cell_classification/workflows/Python%20application/badge.svg)](https://github.com/george-chou/HEp-2_cell_classification/actions)
[![Github All Releases](https://img.shields.io/github/downloads-pre/george-chou/HEp-2_cell_classification/v1.1/total)](https://github.com/george-chou/HEp-2_cell_classification/releases)

## Wiki

<https://github.com/george-chou/HEp-2_cell_classification/wiki>

## Usage

### Download

```
git clone -b hw https://github.com/george-chou/HEp-2_cell_classification.git
cd HEp-2_cell_classification
```

### Train

```
python train.py
```

### Draw training curves

```
python plotter.py
```

### Predict

```
python evaluate.py --target ./test/Golgi.png
```

## Results

<div align=center>
<img width="605" src="https://george-chou-github-io.vercel.app/covers/HEp-2/f12.png"/><br>
<b>Loss curve</b>
</div>

<div align=center>
<img width="605" src="https://george-chou-github-io.vercel.app/covers/HEp-2/f13.png"/><br>
<b>Training and validation accuracy</b>
</div>
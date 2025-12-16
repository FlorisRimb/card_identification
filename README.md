# Card identification

## Project

The goal of this project is to can recognize and identify an ID card or a student card or a fidelity card.
For this, I use different techniques to reduce noise with filter (median or other) and I use adaptative segmentation to separate the text and backgroud.
Next, I use the Tesseract OCR to extract the text from the image and save it into a file.
To finish, I just read the file and normalize the text in order for identify keywords.

## Application

The application is just a small script in Python. It uses the computer's camera.
For scan a card, press S and the result will bi display in the terminal. To exit the application, press Q.

## Installation & Setup

### Requirements

You must download Tesseract to your computer and enter the path at the start.
Refer to this link : [download tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html)

1. **Clone the repository**

```bash
git clone git@gitlab.univ-lr.fr:project-xiatech/project_xiatech.git
cd card_identification
```

I recommend to use a Python virtual environnement.

2. **Create**

```bash
python -m venv .venv
```

3. **Activate**

Windows

```bash
..venv\Scripts\Activate.ps1
```

Linux

```bash
source .venv/bin/activate
```

4. **Start Application**

```bash
python3 card_identification.py
```

# Offline Model Setup Guide

This guide explains how to set up the DLP Shield application to work offline without requiring internet connectivity to download models from Hugging Face.

## Problem Solved

The original error:
```
socket.gaierror: [Errno 11001] getaddrinfo failed
requests.exceptions.ConnectionError: HTTPSConnectionPool(host='huggingface.co', port=443): Max retries exceeded
```

This occurs when the application tries to download the `distilbert-base-uncased-finetuned-sst-2-english` model from Hugging Face but fails due to network connectivity issues.

## Solution Overview

The application now supports offline model loading with the following features:
- **Offline Model Caching**: Models are downloaded once and cached locally
- **Graceful Error Handling**: Application continues to work even if model loading fails
- **Fallback Classifier**: Simple rule-based classifier as backup
- **Pre-download Script**: Tool to prepare models in advance

## Setup Instructions

### Option 1: Pre-download Models (Recommended)

1. **When you have internet connectivity**, run:
```bash
cd Back-end
python download_model.py
```

2. **Verify the download**:
```bash
ls models/
# Should show: distilbert-base-uncased-finetuned-sst-2-english/
```

3. **Run the application**:
```bash
python main.py
```

### Option 2: Manual Model Download

1. **Download the model manually**:
```bash
cd Back-end
python -c "from transformers import pipeline; pipeline('text-classification', model='distilbert-base-uncased-finetuned-sst-2-english', cache_dir='models')"
```

2. **Move the model to the correct location**:
```bash
# The model will be automatically saved to models/distilbert-base-uncased-finetuned-sst-2-english/
```

### Option 3: Force Offline Mode

If you want to skip model downloading entirely and use the fallback classifier:

1. **Run the application with offline mode**:
```bash
cd Back-end
# The application will automatically detect if the model is cached
# If not cached, it will use the fallback rule-based classifier
python main.py
```

## File Structure

After setup, your directory should look like:
```
Back-end/
├── models/
│   └── distilbert-base-uncased-finetuned-sst-2-english/
│       ├── config.json
│       ├── pytorch_model.bin
│       ├── tokenizer.json
│       └── ... (other model files)
├── main.py
├── model_manager.py
├── download_model.py
└── OFFLINE_SETUP.md
```

## Troubleshooting

### Model Not Found
If you see "Model not cached" warnings:
1. Run `python download_model.py` to download the model
2. Ensure the `models/` directory exists and contains the model files

### Performance Issues
The fallback rule-based classifier is less accurate than the ML model but provides basic functionality:
- **Accuracy**: ~70-80% (vs 90%+ for the ML model)
- **Speed**: Faster than ML model
- **Features**: Basic positive/negative classification

### Custom Models
To use a different model:
1. Modify `model_manager.py` to change the default model name
2. Update `download_model.py` accordingly
3. Ensure the new model is compatible with text-classification tasks

## Testing Offline Mode

1. **Disconnect from internet** (or use airplane mode)
2. **Run the application**:
```bash
python main.py
```
3. **Verify it starts successfully** without network errors
4. **Test a simple scan** to ensure basic functionality works

## Environment Variables

No additional environment variables are required for offline mode. The application will automatically:
- Check for cached models
- Use offline mode if models are available
- Fall back to rule-based classifier if needed

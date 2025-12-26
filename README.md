# Mullah-ML

A FastAPI-based machine learning server with GPU support for emotion analysis and other ML tasks.

## 🚀 Quick Start

### First Time Setup

**For Windows users:**
```bash
setup-windows.bat
```

**For Linux/Mac users:**
```bash
chmod +x setup-linux-mac.sh
./setup-linux-mac.sh
```

### Running the Server

**For Windows users:**
```bash
run-windows.bat
```

**For Linux/Mac users:**
```bash
chmod +x run-linux-mac.sh
./run-linux-mac.sh
```

## 📋 Prerequisites

### Required Software
- **Python 3.9-3.12** - Download from [python.org](https://www.python.org/downloads/)
- **CUDA Toolkit** - Required for GPU acceleration (version 11.8+ recommended)
- **cuDNN** - NVIDIA Deep Neural Network library (compatible with your CUDA version)

### System Requirements
- **Windows 10/11** or **Linux/macOS**
- **NVIDIA GPU** with CUDA support (for GPU acceleration)
- **8GB+ RAM** recommended
- **2GB+ free disk space**

## 🔧 Detailed Setup Instructions

### 1. Install Python
- Download and install Python 3.9-3.12 from [python.org](https://www.python.org/downloads/)
- Ensure Python is added to your system PATH
- Verify installation: `python --version`

### 2. Install CUDA Toolkit
- Download CUDA Toolkit from [NVIDIA Developer](https://developer.nvidia.com/cuda-downloads)
- Install with default settings
- Verify installation: `nvcc --version`

### 3. Install cuDNN
- Download cuDNN from [NVIDIA Developer](https://developer.nvidia.com/cudnn)
- Extract and copy files to your CUDA installation directory
- Add cuDNN to your system PATH

### 4. Run Setup Script
The setup script will automatically:
- Check your Python and CUDA installations
- Create a virtual environment
- Install all required Python packages
- Configure PyTorch for your CUDA version

**Windows:**
```bash
setup-windows.bat
```

**Linux/Mac:**
```bash
chmod +x setup-linux-mac.sh
./setup-linux-mac.sh
```

## 🏃‍♂️ Running the Server

After successful setup, start the FastAPI server:

**Windows:**
```bash
run-windows.bat
```

**Linux/Mac:**
```bash
chmod +x run-linux-mac.sh
./run-linux-mac.sh
```

The server will start on `http://localhost:8000` with auto-reload enabled.

## 📚 API Documentation

Once the server is running, you can access:
- **Interactive API docs**: `http://localhost:8000/docs`
- **ReDoc documentation**: `http://localhost:8000/redoc`
- **OpenAPI schema**: `http://localhost:8000/openapi.json`

## 🐛 Troubleshooting

### Common Issues

**"Python not found" error:**
- Ensure Python is installed and added to PATH
- Try using `python3` instead of `python` on Linux/Mac

**"CUDA not found" error:**
- Verify CUDA Toolkit is properly installed
- Check if `nvcc --version` works in terminal
- Ensure cuDNN is installed and configured

**"Virtual environment not found" error:**
- Run the setup script first: `setup-windows.bat` or `./setup-linux-mac.sh`

**Package installation errors:**
- Ensure you have internet connection
- Try upgrading pip: `python -m pip install --upgrade pip`
- Check if your Python version is compatible (3.9-3.12)

### Getting Help
If you encounter issues:
1. Check the error messages in the terminal
2. Verify all prerequisites are installed correctly
3. Ensure you're running the setup script as an administrator (Windows)
4. Check if your CUDA version is supported (11.8+)

## 📦 What Gets Installed

The setup script automatically installs:
- **FastAPI** - Web framework
- **Uvicorn** - ASGI server
- **PyTorch** - Machine learning framework (GPU-enabled)
- **Transformers** - Hugging Face transformers library
- **Other dependencies** - See `requirements.txt` for full list

## 🔄 Updating

To update your environment:
1. Delete the `env` folder
2. Run the setup script again
3. All packages will be reinstalled with latest versions

## 📝 Notes

- The server runs with auto-reload enabled for development
- GPU acceleration requires compatible NVIDIA GPU and drivers
- Virtual environment is created in the `env` folder
- All Python packages are installed in the virtual environment

## 🤝 Contributing

Feel free to contribute to this project by:
- Reporting bugs
- Suggesting new features
- Submitting pull requests

---

**Happy coding! 🎉**
"# COMP258_GRP2"

## Environment Setup

If you do not see .venv at the top of your folder explorer in VS Code:
Open integrated terminal and use following command >>

# Create a virtual environment named .venv:

python -m venv .venv

If .venv already there:
In integrated terminal use the following command >>

# Activate the environment:

# Windows (PowerShell):

.venv\Scripts\Activate

# macOS/Linux:

source .venv/bin/activate

## Install libraries to virtual environment

# Jupyter kernel

pip install jupyter ipykernel

# requirements.txt

pip install -r .\requirements.txt

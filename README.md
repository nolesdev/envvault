# 🔐 EnvVault

EnvVault is an encrypted `.env` vault for developers. It allows you to manage, sync, and share environment variables safely without ever committing plaintext secrets to your repository.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

## The Problem
`.env` files get duplicated across developer machines, drift out-of-sync, or worse, get accidentally committed to version control. 

## The Solution
EnvVault creates an encrypted `.envvault.json` file in your repository that you CAN commit. It uses AES-256 encryption via Fernet. Only developers with the vault password can access the variables inside. It also supports multiple environment profiles (development, staging, production) within a single vault.

## Features
- **AES-256 Encrypted Vault:** Store your secrets securely.
- **Multiple Environments:** `default`, `staging`, `production`, etc.
- **Import / Export:** Easily move existing `.env` files in and out.
- **Diff:** Compare variables between environments.
- **Web Dashboard:** A beautiful dark-mode UI to manage your vault visually.
- **Team Sharing:** Share an encrypted vault file safely.

## Installation

```bash
pip install envvault
```
*For development: `pip install -e .`*

## Usage

### 1. Initialize a Vault
```bash
envvault init
```
*You will be prompted to set a master password.*

### 2. Manage Variables
```bash
# Add or update
envvault set API_KEY=sk_test_12345

# Retrieve
envvault get API_KEY

# List all
envvault list

# Delete
envvault delete API_KEY
```

### 3. Work with Environments
```bash
# Switch to production
envvault use production

# Add production variables
envvault set API_KEY=sk_prod_98765

# See differences between environments
envvault diff default production
```

### 4. Import & Export
```bash
# Export to standard .env format
envvault export > .env

# Import existing .env file
envvault import .env
```

### 5. Web UI Dashboard
Launch the visual dashboard to manage secrets in your browser:
```bash
envvault ui
```
*(Variables are visually masked until hovered!)*

### 6. Team Sharing
Generate an encrypted vault payload to securely share with team members:
```bash
envvault share --output team.vault.json
```

## Security
EnvVault uses PBKDF2 with SHA256 (480,000 iterations) to derive an encryption key from your password, and Fernet (AES-128-CBC with HMAC-SHA256) to encrypt your variables. The vault structure ensures keys and values remain completely obfuscated.

> **Note:** Do not forget your vault password! There is no recovery mechanism if the password is lost.

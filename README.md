# 🎵 YouTube Audio Downloader

Aplicação local para baixar o áudio de vídeos do YouTube em **MP3** ou **WAV**. Os arquivos são salvos na pasta `downloads/` e a interface é aberta automaticamente no navegador.

![Prévia da interface do YouTube Audio Downloader](docs/interface-preview.svg)

## ⚠️ Uso responsável

Baixe somente vídeos e conteúdo que você tenha autorização para usar.

## 📋 Dependências

- macOS
- Python 3.10 ou superior
- Homebrew
- FFmpeg
- `yt-dlp`

Para separar as pistas em um processo posterior, o projeto pode usar opcionalmente:

- `demucs`
- `numpy`
- `torch`

## 🚀 Como executar

### 1. Instale o Homebrew

Caso ainda não tenha o Homebrew:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 2. Instale o Python e o FFmpeg

```bash
brew install python@3.13 ffmpeg
```

Verifique o Python:

```bash
python3.13 --version
ffmpeg -version
```

### 3. Entre na pasta do projeto

```bash
cd /Users/SEU_USUARIO/Developer/youtubeDownloder
```

### 4. Crie o ambiente virtual

```bash
python3.13 -m venv .venv
```

### 5. Ative o ambiente virtual

```bash
source .venv/bin/activate
```

O nome `(.venv)` aparecerá no início do terminal.

### 6. Instale as dependências

```bash
python -m pip install --upgrade pip yt-dlp
```

Para usar a ferramenta opcional de separação de áudio:

```bash
python -m pip install demucs numpy torch
```

### 7. Inicie o aplicativo

```bash
python app.py
```

O servidor iniciará em:

```text
http://127.0.0.1:8765
```

A página também deve abrir automaticamente no navegador.

### 8. Faça o download

1. Cole o endereço do vídeo no campo **Link do YouTube**.
2. Escolha **MP3** ou **WAV**.
3. Para MP3, selecione a qualidade.
4. Clique em **Baixar áudio**.

Os arquivos ficam em:

```text
downloads/
```

## 🎸 Separação opcional de guitarra com Demucs

Com o ambiente virtual ativado, use:

```bash
demucs -n htdemucs_6s --two-stems=guitar "downloads/ARQUIVO.wav"
```

Substitua `ARQUIVO.wav` pelo nome real do arquivo baixado. O resultado será criado em uma pasta dentro de `separated/`.

## 🛑 Encerrar o servidor

No terminal onde o aplicativo está rodando:

```text
Ctrl+C
```

Para desativar o ambiente virtual:

```bash
deactivate
```

## 🔧 Problemas comuns

### `command not found: pip`

Use o pip associado ao Python:

```bash
python -m pip install --upgrade yt-dlp
```

### `The page needs to be reloaded`

Atualize o `yt-dlp`:

```bash
source .venv/bin/activate
python -m pip install --upgrade yt-dlp
```

Depois reinicie o aplicativo.

### `No module named 'numpy'`

No ambiente virtual:

```bash
python -m pip install --upgrade numpy torch demucs
```

### `ffmpeg não encontrado`

Instale ou atualize o FFmpeg:

```bash
brew install ffmpeg
```

### Python incompatível

Use Python 3.10 ou superior. Com este projeto, a configuração recomendada é Python 3.13:

```bash
brew install python@3.13
python3.13 -m venv .venv
source .venv/bin/activate
```

## 📁 Estrutura do projeto

```text
youtubeDownloder/
├── app.py              # Servidor e processamento dos downloads
├── templates/
│   └── index.html      # Interface web
├── downloads/          # Arquivos gerados
├── .venv/              # Ambiente virtual Python
├── .gitignore
└── README.md
```

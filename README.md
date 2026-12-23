# Watermark Remover — Área de Restauração

Aplicativo desktop em Python para restaurar uma região retangular selecionada pelo usuário em imagens e vídeos próprios/autorizados.

## Recursos
- Imagens: PNG, JPG, JPEG, BMP, TIFF e WEBP.
- Vídeos: MP4, MOV, AVI, MKV e M4V (dependendo dos codecs disponíveis).
- Seleção visual de uma região retangular.
- Restauração por OpenCV Inpainting (método Telea).
- Vídeo: aplica a mesma região em todos os quadros.
- Preserva resolução e FPS quando o arquivo de origem permite.
- Preservação de áudio via FFmpeg, caso esteja instalado.

## Requisitos
- Windows 10/11.
- Python 3.10 ou 3.11 recomendado.
- FFmpeg opcional (para copiar o áudio original do vídeo).

## Instalação
Abra o terminal dentro da pasta do projeto:

```bash
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Executar
```bash
python main.py
```

## Como usar
1. Clique em **Abrir arquivo**.
2. Escolha uma imagem ou vídeo.
3. Clique em **Selecionar área e restaurar**.
4. Escolha o nome e o local de saída.
5. Na janela do OpenCV, arraste um retângulo sobre a área que deseja reconstruir.
6. Pressione ENTER ou ESPAÇO para confirmar; pressione C para cancelar.
7. Aguarde o processamento.

## FFmpeg (opcional)
Para preservar o áudio dos vídeos, instale FFmpeg e adicione a pasta `bin` ao PATH do Windows. Depois, feche e reabra o terminal.

Verifique com:
```bash
ffmpeg -version
```

## Limitações importantes
- O método clássico de inpainting funciona melhor em regiões pequenas e fundos relativamente simples.
- Em vídeos, a mesma coordenada é restaurada em todos os quadros. Se a câmera ou o objeto se mover, o resultado pode variar.
- A ferramenta não faz reconstrução generativa avançada e pode deixar artefatos.
- A codificação do vídeo pode alterar ligeiramente a qualidade. Guarde sempre o original.
- Use somente em conteúdo próprio ou para o qual você tenha autorização de edição.

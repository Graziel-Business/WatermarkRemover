import os
import shutil
import subprocess
import tempfile
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import cv2
import numpy as np
from PIL import Image, ImageTk

APP_TITLE = "Watermark Remover — Área de Restauração"
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}
VIDEO_EXTS = {".mp4", ".mov", ".avi", ".mkv", ".m4v"}


class WatermarkRemoverApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("900x620")
        self.root.minsize(760, 540)
        self.root.configure(bg="#101522")

        self.file_path = None
        self.preview_image = None
        self.busy = False

        self._style()
        self._build_ui()

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "TProgressbar",
            troughcolor="#263247",
            background="#6c7cff",
            bordercolor="#263247",
            lightcolor="#6c7cff",
            darkcolor="#6c7cff",
        )

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#101522")
        header.pack(fill="x", padx=28, pady=(24, 8))

        tk.Label(
            header, text="WATERMARK REMOVER",
            font=("Segoe UI", 20, "bold"),
            fg="#f3f6ff", bg="#101522"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Restaure áreas selecionadas em imagens e vídeos próprios.",
            font=("Segoe UI", 10),
            fg="#9eabc2", bg="#101522"
        ).pack(anchor="w", pady=(5, 0))

        panel = tk.Frame(
            self.root, bg="#192235",
            highlightbackground="#2b3851", highlightthickness=1
        )
        panel.pack(fill="both", expand=True, padx=28, pady=18)

        self.file_label = tk.Label(
            panel, text="Nenhum arquivo selecionado",
            font=("Segoe UI", 11), fg="#c4cee0", bg="#192235",
            wraplength=760, justify="left"
        )
        self.file_label.pack(anchor="w", padx=22, pady=(22, 12))

        buttons = tk.Frame(panel, bg="#192235")
        buttons.pack(fill="x", padx=22, pady=8)

        self.open_button = self._button(buttons, "Abrir arquivo", self.open_file)
        self.open_button.pack(side="left", padx=(0, 10))

        self.process_button = self._button(
            buttons, "Selecionar área e restaurar", self.start_processing,
            primary=True
        )
        self.process_button.pack(side="left")

        self.preview = tk.Label(
            panel, text="A pré-visualização aparecerá aqui",
            font=("Segoe UI", 12), fg="#7f8ca5", bg="#131c2b",
            width=80, height=18
        )
        self.preview.pack(fill="both", expand=True, padx=22, pady=18)

        self.progress = ttk.Progressbar(
            panel, mode="determinate", maximum=100
        )
        self.progress.pack(fill="x", padx=22, pady=(0, 8))

        self.status = tk.Label(
            panel, text="Pronto", font=("Segoe UI", 9),
            fg="#9eabc2", bg="#192235"
        )
        self.status.pack(anchor="w", padx=22, pady=(0, 18))

        footer = tk.Label(
            self.root,
            text="Dica: selecione somente uma região do seu próprio conteúdo. "
                 "O vídeo será processado com a mesma área em todos os quadros.",
            font=("Segoe UI", 9), fg="#78869f", bg="#101522",
            wraplength=840, justify="left"
        )
        footer.pack(fill="x", padx=28, pady=(0, 18))

    def _button(self, parent, text, command, primary=False):
        bg = "#6477f5" if primary else "#2b3851"
        fg = "#ffffff"
        return tk.Button(
            parent, text=text, command=command,
            font=("Segoe UI", 10, "bold"),
            bg=bg, fg=fg, activebackground="#8290ff",
            activeforeground="#ffffff", relief="flat",
            bd=0, padx=16, pady=11, cursor="hand2"
        )

    def open_file(self):
        if self.busy:
            return
        path = filedialog.askopenfilename(
            title="Escolha uma imagem ou vídeo",
            filetypes=[
                ("Mídia suportada", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff "
                                    "*.webp *.mp4 *.mov *.avi *.mkv *.m4v"),
                ("Todos os arquivos", "*.*"),
            ],
        )
        if not path:
            return

        ext = os.path.splitext(path)[1].lower()
        if ext not in IMAGE_EXTS | VIDEO_EXTS:
            messagebox.showerror("Formato não suportado", "Escolha uma imagem ou vídeo compatível.")
            return

        self.file_path = path
        self.file_label.config(text=os.path.basename(path))
        self.status.config(text="Carregando pré-visualização...")
        self.root.update_idletasks()

        try:
            if ext in IMAGE_EXTS:
                frame = cv2.imread(path, cv2.IMREAD_COLOR)
            else:
                cap = cv2.VideoCapture(path)
                ok, frame = cap.read()
                cap.release()
                if not ok:
                    frame = None

            if frame is None:
                raise ValueError("Não foi possível abrir o arquivo.")

            self._show_preview(frame)
            self.status.config(text="Arquivo carregado. Clique em 'Selecionar área e restaurar'.")
        except Exception as exc:
            messagebox.showerror("Erro ao abrir", str(exc))
            self.status.config(text="Falha ao carregar arquivo.")

    def _show_preview(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = Image.fromarray(rgb)
        image.thumbnail((790, 350))
        self.preview_image = ImageTk.PhotoImage(image)
        self.preview.config(image=self.preview_image, text="", width=0, height=0)

    def start_processing(self):
        if self.busy:
            return
        if not self.file_path:
            messagebox.showinfo("Selecione um arquivo", "Abra uma imagem ou vídeo primeiro.")
            return

        ext = os.path.splitext(self.file_path)[1].lower()
        is_video = ext in VIDEO_EXTS

        output_types = (
            [("MP4", "*.mp4")] if is_video
            else [("PNG", "*.png"), ("JPEG", "*.jpg")]
        )
        default_ext = ".mp4" if is_video else ".png"
        output = filedialog.asksaveasfilename(
            title="Salvar resultado",
            defaultextension=default_ext,
            initialfile=f"{os.path.splitext(os.path.basename(self.file_path))[0]}_restaurado{default_ext}",
            filetypes=output_types,
        )
        if not output:
            return

        self.busy = True
        self.open_button.config(state="disabled")
        self.process_button.config(state="disabled")
        self.progress["value"] = 0
        self.status.config(text="Preparando seleção da área...")

        worker = threading.Thread(
            target=self._process_worker, args=(self.file_path, output, is_video),
            daemon=True
        )
        worker.start()

    def _process_worker(self, source, output, is_video):
        try:
            if is_video:
                self._process_video(source, output)
            else:
                self._process_image(source, output)
            self.root.after(0, lambda: self._finish(True, output))
        except Exception as exc:
            self.root.after(0, lambda e=str(exc): self._finish(False, e))

    def _select_roi(self, frame):
        # OpenCV opens a selection window. Drag a rectangle and press ENTER/SPACE.
        # Press C to cancel.
        display = frame.copy()
        max_w, max_h = 1100, 760
        h, w = display.shape[:2]
        scale = min(max_w / w, max_h / h, 1.0)
        if scale < 1:
            display = cv2.resize(
                display, (int(w * scale), int(h * scale)),
                interpolation=cv2.INTER_AREA
            )
        title = "Selecione a área para restaurar — ENTER confirma / C cancela"
        roi = cv2.selectROI(title, display, showCrosshair=True, fromCenter=False)
        cv2.destroyWindow(title)
        x, y, rw, rh = [int(v) for v in roi]
        if rw <= 0 or rh <= 0:
            raise RuntimeError("Seleção cancelada ou vazia.")
        if scale < 1:
            x, y, rw, rh = [int(round(v / scale)) for v in (x, y, rw, rh)]
        return x, y, rw, rh

    @staticmethod
    def _make_mask(shape, roi):
        h, w = shape[:2]
        x, y, rw, rh = roi
        x = max(0, min(x, w - 1))
        y = max(0, min(y, h - 1))
        x2 = max(x + 1, min(x + rw, w))
        y2 = max(y + 1, min(y + rh, h))
        mask = np.zeros((h, w), dtype=np.uint8)
        mask[y:y2, x:x2] = 255
        return mask

    def _process_image(self, source, output):
        image = cv2.imread(source, cv2.IMREAD_COLOR)
        if image is None:
            raise RuntimeError("Não foi possível ler a imagem.")
        roi = self._select_roi(image)
        mask = self._make_mask(image.shape, roi)
        restored = cv2.inpaint(image, mask, 5, cv2.INPAINT_TELEA)
        if not cv2.imwrite(output, restored):
            raise RuntimeError("Não foi possível salvar a imagem.")
        self.root.after(0, lambda: self.progress.configure(value=100))

    def _process_video(self, source, output):
        cap = cv2.VideoCapture(source)
        if not cap.isOpened():
            raise RuntimeError("Não foi possível abrir o vídeo.")

        ok, first = cap.read()
        if not ok:
            cap.release()
            raise RuntimeError("O vídeo não contém quadros legíveis.")

        roi = self._select_roi(first)
        mask = self._make_mask(first.shape, roi)

        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not fps or fps <= 0:
            fps = 30.0
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 0

        output_dir = os.path.dirname(os.path.abspath(output))
        os.makedirs(output_dir, exist_ok=True)
        fd, temp_video = tempfile.mkstemp(suffix=".mp4", dir=output_dir)
        os.close(fd)

        writer = cv2.VideoWriter(
            temp_video, cv2.VideoWriter_fourcc(*"mp4v"),
            fps, (width, height)
        )
        if not writer.isOpened():
            cap.release()
            os.remove(temp_video)
            raise RuntimeError("Não foi possível iniciar a gravação do vídeo.")

        processed = 0
        frame = first
        try:
            while True:
                if frame.shape[:2] != (height, width):
                    frame = cv2.resize(frame, (width, height))
                restored = cv2.inpaint(frame, mask, 5, cv2.INPAINT_TELEA)
                writer.write(restored)
                processed += 1

                if total > 0:
                    percent = min(99, int(processed * 100 / total))
                    self.root.after(0, lambda p=percent: self.progress.configure(value=p))
                    self.root.after(0, lambda n=processed, t=total:
                                    self.status.config(text=f"Processando vídeo: {n}/{t} quadros"))

                ok, frame = cap.read()
                if not ok:
                    break
        finally:
            cap.release()
            writer.release()

        # OpenCV does not preserve audio. If FFmpeg is installed, copy the
        # original audio stream into the restored video.
        ffmpeg = shutil.which("ffmpeg")
        if ffmpeg:
            muxed = output + ".muxed.mp4"
            command = [
                ffmpeg, "-y", "-i", temp_video, "-i", source,
                "-map", "0:v:0", "-map", "1:a?",
                "-c:v", "copy", "-c:a", "aac",
                "-shortest", muxed
            ]
            result = subprocess.run(
                command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True
            )
            if result.returncode == 0 and os.path.exists(muxed):
                shutil.move(muxed, output)
                os.remove(temp_video)
            else:
                if os.path.exists(muxed):
                    os.remove(muxed)
                shutil.move(temp_video, output)
                self.root.after(
                    0, lambda: self.status.config(
                        text="Vídeo salvo, mas não foi possível preservar o áudio."
                    )
                )
        else:
            shutil.move(temp_video, output)
            self.root.after(
                0, lambda: self.status.config(
                    text="Vídeo salvo sem áudio. Instale FFmpeg para preservar a faixa sonora."
                )
            )

        self.root.after(0, lambda: self.progress.configure(value=100))

    def _finish(self, success, message):
        self.busy = False
        self.open_button.config(state="normal")
        self.process_button.config(state="normal")

        if success:
            self.status.config(text=f"Concluído: {message}")
            messagebox.showinfo("Processamento concluído", f"Arquivo salvo em:\n{message}")
        else:
            self.status.config(text="O processamento não foi concluído.")
            messagebox.showerror("Erro no processamento", message)


def main():
    root = tk.Tk()
    WatermarkRemoverApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

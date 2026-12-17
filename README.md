# Ioskeley Sarasa TC

終端機用的等寬字型：英文和圖示用 **Ioskeley Mono Term Nerd Font**，中文用**更紗黑體 Sarasa Term TC**。

A monospace terminal font: Latin and icons from Ioskeley Mono Term Nerd Font, Chinese, Japanese and Korean from Sarasa Term TC.

![預覽](preview.png)

## 為什麼要合

Ioskeley Mono 沒有中文字。有的終端機跟別的字型借中文時，斜體會借錯字，例如「中文」變成「丄卩」（在 Windows 的 herdr 上看到的）。把中文放進同一個字型，就不用借了。

## 安裝

1. 到 [Releases](https://github.com/crytropy/ioskeley-sarasa-tc/releases/latest) 下載 zip，解壓縮。
2. 選取 6 個 `.ttf`，按右鍵 → 安裝。
3. 終端機的字型選 `Ioskeley Sarasa TC`。

herdr 可以不裝進系統：把 `.ttf` 放進 `~/.config/herdr-app/fonts/`，再把 `settings.json` 的 `"font"` 改成 `"Ioskeley Sarasa TC"`。

有 Regular、Medium、Bold，各有正體和斜體。更紗黑體沒有 Medium，所以 Medium 的中文用 Regular。

一個中文字佔兩格，一格 600，字放在格子中間，所以中文的字距比更紗黑體寬。

## 換成斜線 0

預設的 0 中間是一點。斜線的 0 也在字型裡，有兩種換法：

- **終端機可以設 OpenType 功能**：打開 `zero`，不用改字型。例如 Windows Terminal 的 `settings.json`：

  ```json
  "font": { "face": "Ioskeley Sarasa TC", "features": { "zero": 1 } }
  ```

- **不能設的（例如 herdr）**：用 `slashed_zero.py` 把兩個 0 對調，再改裝輸出資料夾裡的 `.ttf`。需要 Python：

  ```sh
  pip install -r requirements.txt
  python slashed_zero.py <放 IoskeleySarasaTC-*.ttf 的資料夾> <輸出資料夾>
  ```

  字型名稱不變，終端機的設定不用改。裝好後重開終端機。想換回點點 0，裝回原本的 `.ttf`。

## 自己合

需要 Python、Ioskeley Mono Term Nerd Font 2.2.0、Sarasa Term TC 1.0.44。把兩邊的 `.ttf` 放在同一個資料夾：

```sh
pip install -r requirements.txt
python merge.py <字型資料夾> <輸出資料夾>
```

## 授權

字型是 [SIL Open Font License 1.1](OFL.txt)。裡面每一部分原本的授權在 [`licenses/`](licenses/README.md)。`merge.py` 也用同一份授權。

這是非官方的合併版，不是 Ioskeley Mono、更紗黑體或 Nerd Fonts 的作者做的，他們也沒有背書。有問題請開在這個 repo，不要去找他們。

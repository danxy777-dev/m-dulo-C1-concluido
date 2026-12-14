# -*- coding: utf-8 -*-
"""
Utilitário da Área de Transferência do Sistema (utils/clipboard_helper.py)
==========================================================================
Fornece leitura e limpeza da área de transferência (clipboard) do Windows
usando exclusivamente a biblioteca padrão do Python (`ctypes` + API Win32
`user32` / `kernel32`).

Por que usar `ctypes` (Win32 API) em vez de `execute_script()` ou `tkinter`?
1. A prova PROÍBE explicitamente scripts JavaScript (`execute_script()`),
   portanto não podemos ler `navigator.clipboard.readText()` via JS.
2. Diferente do `tkinter.Tk()`, a API Win32 NÃO cria janelas GUI nem rouba o
   foco da janela do Google Chrome (evitando erros `Document is not focused`
   ao clicar no botão 'Copiar' da aplicação).
3. Não exige instalação de bibliotecas de terceiros (como `pyperclip`).
"""

import ctypes
from ctypes import wintypes

# Formato padrão Unicode (UTF-16LE) do clipboard no Windows
CF_UNICODETEXT = 13

_user32 = ctypes.WinDLL("user32", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

# Declaração explícita de tipos para compatibilidade segura em Windows 64-bit
_user32.OpenClipboard.argtypes = [wintypes.HWND]
_user32.OpenClipboard.restype = wintypes.BOOL
_user32.EmptyClipboard.argtypes = []
_user32.EmptyClipboard.restype = wintypes.BOOL
_user32.IsClipboardFormatAvailable.argtypes = [wintypes.UINT]
_user32.IsClipboardFormatAvailable.restype = wintypes.BOOL
_user32.GetClipboardData.argtypes = [wintypes.UINT]
_user32.GetClipboardData.restype = wintypes.HANDLE
_user32.CloseClipboard.argtypes = []
_user32.CloseClipboard.restype = wintypes.BOOL

_kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
_kernel32.GlobalLock.restype = ctypes.c_void_p
_kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
_kernel32.GlobalUnlock.restype = wintypes.BOOL


def clear_clipboard() -> None:
    """
    Limpa o conteúdo atual da área de transferência do Windows sem criar
    nenhuma janela GUI e sem interferir no foco do navegador.
    """
    if not _user32.OpenClipboard(None):
        return
    try:
        _user32.EmptyClipboard()
    finally:
        _user32.CloseClipboard()


def get_clipboard_text() -> str:
    """
    Lê e retorna o texto Unicode atualmente armazenado na área de transferência
    do Windows (ou string vazia se não houver texto disponível).
    """
    if not _user32.OpenClipboard(None):
        return ""
    try:
        if not _user32.IsClipboardFormatAvailable(CF_UNICODETEXT):
            return ""
        handle = _user32.GetClipboardData(CF_UNICODETEXT)
        if not handle:
            return ""
        pointer = _kernel32.GlobalLock(handle)
        if not pointer:
            return ""
        try:
            text = ctypes.wstring_at(pointer)
            return text.strip()
        finally:
            _kernel32.GlobalUnlock(handle)
    finally:
        _user32.CloseClipboard()

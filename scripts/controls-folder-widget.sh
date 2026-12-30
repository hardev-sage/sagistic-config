#!/usr/bin/env bash
if [ -f /tmp/sagistic_folder_open ]; then
  printf '{"text":"󰉋  OPEN","class":"open","tooltip":"Controls Folder (Open)"}\n'
else
  printf '{"text":"󰉋  CONTROLS","class":"closed","tooltip":"Controls Folder"}\n'
fi

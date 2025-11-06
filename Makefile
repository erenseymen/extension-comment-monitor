.PHONY: install run build-flatpak

install:
	pip3 install -r requirements.txt

run:
	PYTHONPATH=src python3 src/main.py

build-flatpak:
	flatpak-builder --user --install --force-clean build-dir flatpak/com.github.extensioncommentmonitor.yml

run-flatpak:
	flatpak run com.github.extensioncommentmonitor


[app]
title = NEXA KIDS AFRICA
package.name = nexakids
package.domain = org.nexakids
source.dir = .
source.include_exts = py,png,jpg,kv,json,ogg,wav,ttf
source.exclude_dirs = tests,tools,.github,bin,__pycache__
version = 1.0.0
# Versions a FIGER apres test (proposition, a verifier sur votre environnement)
requirements = python3==3.11.5,hostpython3==3.11.5,kivy==2.3.0
orientation = portrait
fullscreen = 0
icon.filename = %(source.dir)s/assets/icon.png
presplash.filename = %(source.dir)s/assets/presplash.png
android.presplash_color = #209CE2
# Aucune permission par defaut : INTERNET seulement si une fonction en ligne existe
android.permissions =
android.archs = arm64-v8a
android.accept_sdk_license = True
android.api = 34
android.minapi = 24
p4a.branch = v2024.01.21
[buildozer]
log_level = 2
warn_on_root = 1

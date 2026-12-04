# Jiha Birthday Universe — Black / Pink / Purple Edition

A birthday celebration site with a dark cosmic atmosphere (no separate Galaxy page), a creator-managed read-only album, games, music, gifts, wishes, and a grand finale.

## Creator-only photo album
Put `.jpg`, `.jpeg`, `.png`, `.webp`, or `.gif` files in `static/assets/birthday-album/`. Visitors can view the photos but cannot upload or change them. Prefix filenames with numbers to control display order.

## Run in Termux
```sh
pkg update -y
pkg install python openjdk-17 php unzip -y
pip install -r requirements.txt
bash java-engine/build.sh
python app.py
```
Open `http://localhost:2000`; gate password: `jiha`.

## Birthday extras
- Black background with pink/purple cosmic starfield
- Blueberry Gang intro
- Creator-only photo album with lightbox and slideshow
- Random compliment button
- Candle wish confetti and grand-finale celebration
- Star Catch, Tic Tac Toe, Memory Flip, and shared room game

## Notes
The wishes wall is a separate visitor-submitted text feature. The photo album remains creator-managed and read-only. On Render, use persistent storage if you need uploaded runtime data to survive restarts.

Credit: MAKE BY LDR

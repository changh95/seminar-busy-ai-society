#!/bin/zsh
# index.html 의 deck.css / deck.js 주소 ?v= 를 지금 시각으로 올림 (CSS·JS 를 고친 뒤 실행)
cd "${0:A:h}/.."
V=$(date +%Y%m%d%H%M%S)
sed -i '' -E "s#(assets/css/deck\.css)\?v=[0-9]+#\1?v=$V#; s#(assets/js/deck\.js)\?v=[0-9]+#\1?v=$V#" index.html
grep -o 'deck\.\(css\|js\)?v=[0-9]*' index.html | tr '\n' ' '; echo

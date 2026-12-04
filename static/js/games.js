(()=>{'use strict';
const $=id=>document.getElementById(id);
document.querySelectorAll('[data-game]').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('[data-game]').forEach(x=>x.classList.toggle('selected',x===b));document.querySelectorAll('.game-panel').forEach(x=>x.classList.toggle('hidden',x.id!=='game-'+b.dataset.game));}));
/* Star Catch */
let catchOn=false,catchScore=0,catchTime=30,starY=-35,starX=.5,basketX=.5,catchTimer=null,fallRAF=0;
const arena=$('catch-arena'),star=$('falling-star'),basket=$('catch-basket');
function placeCatch(){star.style.left=(starX*100)+'%';star.style.top=starY+'px';basket.style.left=(basketX*100)+'%';}
function spawnStar(){starY=-35;starX=.08+Math.random()*.84;placeCatch();}
function catchFrame(){if(!catchOn)return;starY+=3.4;placeCatch();if(starY>arena.clientHeight-65){spawnStar();}else if(starY>arena.clientHeight-110&&Math.abs(starX-basketX)<.13){catchScore++;$('catch-score').textContent=catchScore;spawnStar();}fallRAF=requestAnimationFrame(catchFrame);}
function moveBasket(dx){basketX=Math.max(.08,Math.min(.92,basketX+dx));placeCatch();}
$('catch-left').addEventListener('click',()=>moveBasket(-.12));$('catch-right').addEventListener('click',()=>moveBasket(.12));
arena.addEventListener('pointermove',e=>{if(!catchOn)return;const r=arena.getBoundingClientRect();basketX=Math.max(.08,Math.min(.92,(e.clientX-r.left)/r.width));placeCatch();});
$('catch-start').addEventListener('click',()=>{clearInterval(catchTimer);cancelAnimationFrame(fallRAF);catchOn=true;catchScore=0;catchTime=30;$('catch-score').textContent='0';$('catch-time').textContent='30s';$('catch-message').textContent='Catch as many as you can!';$('catch-hint').classList.add('hidden');spawnStar();fallRAF=requestAnimationFrame(catchFrame);catchTimer=setInterval(()=>{catchTime--;$('catch-time').textContent=catchTime+'s';if(catchTime<=0){catchOn=false;clearInterval(catchTimer);cancelAnimationFrame(fallRAF);$('catch-message').textContent=`Time! You caught ${catchScore} stars. ${catchScore>=15?'Amazing reflexes! ✨':'Lovely try—one more round? 🌷'}`;}},1000);});
addEventListener('keydown',e=>{if(e.key==='ArrowLeft')moveBasket(-.07);if(e.key==='ArrowRight')moveBasket(.07);});
/* Tic Tac Toe */
let board=Array(9).fill(''),turn='X',tttDone=false;const wins=[[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];
function paintTTT(){document.querySelectorAll('.ttt-cell').forEach((b,i)=>{b.textContent=board[i];b.disabled=!!board[i]||tttDone;b.classList.toggle('x',board[i]==='X');b.classList.toggle('o',board[i]==='O');});$('ttt-turn').textContent=turn;}
function resetTTT(){board=Array(9).fill('');turn='X';tttDone=false;$('ttt-message').textContent="X's turn";paintTTT();}
document.querySelectorAll('.ttt-cell').forEach(b=>b.addEventListener('click',()=>{const i=Number(b.dataset.cell);if(tttDone||board[i])return;board[i]=turn;const win=wins.find(line=>line.every(n=>board[n]===turn));if(win){tttDone=true;$('ttt-message').textContent=`${turn} wins! Well played 🎉`;}else if(board.every(Boolean)){tttDone=true;$('ttt-message').textContent="It's a draw! One more round? 💗";}else{turn=turn==='X'?'O':'X';$('ttt-message').textContent=`${turn}'s turn`;}paintTTT();}));
$('ttt-reset').addEventListener('click',resetTTT);paintTTT();
/* Memory match */
const symbols=['🌷','🌟','🧁','🦋','🍓','🎀'];let cards=[],flipped=[],matched=0,moves=0,memoryLock=false;
function setupMemory(){cards=[...symbols,...symbols].sort(()=>Math.random()-.5);flipped=[];matched=0;moves=0;memoryLock=false;$('memory-moves').textContent='0';$('memory-message').textContent='Find the matching pairs!';$('memory-board').innerHTML=cards.map((s,i)=>`<button class="memory-card" data-card="${i}" aria-label="Hidden card">?</button>`).join('');$('memory-board').querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>flipCard(Number(b.dataset.card))));}
function flipCard(i){if(memoryLock||flipped.includes(i)||$('memory-board').children[i].classList.contains('matched'))return;const b=$('memory-board').children[i];b.textContent=cards[i];b.classList.add('revealed');flipped.push(i);if(flipped.length===2){moves++;$('memory-moves').textContent=moves;if(cards[flipped[0]]===cards[flipped[1]]){flipped.forEach(n=>$('memory-board').children[n].classList.add('matched'));matched+=2;flipped=[];if(matched===cards.length)$('memory-message').textContent=`All pairs found in ${moves} moves! Brilliant! 💖`;}else{memoryLock=true;setTimeout(()=>{flipped.forEach(n=>{const c=$('memory-board').children[n];c.textContent='?';c.classList.remove('revealed');});flipped=[];memoryLock=false;},750);}}}
$('memory-reset').addEventListener('click',setupMemory);setupMemory();
/* Shared room scoreboard */
let room='',playerName='Player',roomScore=0,roomPoll=null;
$('new-room').addEventListener('click',async()=>{try{const d=await(await fetch('/api/room/new')).json();$('room-id').value=d.room;}catch(e){$('room-status').textContent='Could not create room. Try again.';}});
$('join-room').addEventListener('click',joinRoom);
$('room-heart').addEventListener('click',()=>{if(!room)return;roomScore++;$('room-score').textContent=roomScore+' points';syncRoom();});
async function joinRoom(){room=$('room-id').value.trim().toUpperCase();playerName=$('player-name').value.trim()||'Player';if(room.length<4){$('room-status').textContent='Room ID needs at least 4 characters.';return;}roomScore=0;$('room-heart').disabled=false;$('room-score').textContent='0 points';await syncRoom();clearInterval(roomPoll);roomPoll=setInterval(syncRoom,2200);}
async function syncRoom(){if(!room)return;try{const r=await fetch('/api/room/sync',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({room,name:playerName,score:roomScore})});const d=await r.json();if(!r.ok)throw Error(d.error||'Room unavailable');$('room-count').textContent=d.count+'/4';$('room-status').textContent=`Connected to ${d.room} · Share this ID with friends`; $('room-players').innerHTML=d.players.map((p,i)=>`<li><span>${i+1}. ${escapeHTML(p.name)}</span><b>${p.score} pts</b></li>`).join('');}catch(e){$('room-status').textContent=e.message;}}
function escapeHTML(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
})();
<?php
declare(strict_types=1);
function clean_text(string $s, int $limit=500): string { $s=trim(strip_tags($s)); return mb_substr($s,0,$limit,'UTF-8'); }
function room_code(): string { $alphabet='ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; $out=''; for($i=0;$i<6;$i++) $out.=$alphabet[random_int(0,strlen($alphabet)-1)]; return $out; }
function room_valid(string $code): bool { return (bool)preg_match('/^[A-HJ-NP-Z2-9]{4,8}$/i',$code); }
function greeting_card(string $name,string $wish): array { return ['title'=>'Happy Birthday, '.clean_text($name,40).'!','message'=>clean_text($wish,600),'credit'=>'MAKE BY LDR']; }
$action=$argv[1]??'';
if(PHP_SAPI==='cli' && $action==='health'){echo json_encode(['ok'=>true,'php'=>PHP_VERSION]); exit;}
header('Content-Type: application/json; charset=utf-8');
$body=json_decode(file_get_contents('php://input'),true)??[];
switch($body['action']??'') {
 case 'room': echo json_encode(['room'=>room_code()]); break;
 case 'validate': echo json_encode(['valid'=>room_valid((string)($body['room']??''))]); break;
 case 'card': echo json_encode(greeting_card((string)($body['name']??'Jiha'),(string)($body['wish']??'')),JSON_UNESCAPED_UNICODE); break;
 default: http_response_code(400); echo json_encode(['error'=>'Supported actions: room, validate, card']);
}

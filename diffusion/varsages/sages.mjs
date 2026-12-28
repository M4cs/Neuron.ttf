import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,art} from './ink.mjs'
function spark(g,x,y,r=3){
 const {p,l,d}=g
 p(Y,[x-r,y,x-1,y-1,x,y-r-1,x+1,y-1,x+r+1,y,x+1,y+1,x,y+r+1,x-1,y+1])
 l(Y,1,[x-r,y,x+r,y]);l(Y,1,[x,y-r,x,y+r])
 d(F,x,y);d(F,x,y-1)
}
function hat(g,j){
 const {d,e,l,p}=g
 // The lower brim must clear both arched brows.
 const crown=[
  '13 23 Q15 11 24 9 L23 6 Q32 4 42 5 L55 2 L69 8 L62 9 L56 8 L48 11 L58 15 L57 20 L64 24',
  '14 23 Q19 12 26 11 L20 9 L30 5 L18 5 L13 11 L8 9 Q8 3 22 2 L45 4 L42 10 L56 13 L58 21',
  '15 23 Q19 14 30 9 L27 7 L39 5 L58 2 L69 7 L66 15 L61 9 L54 9 L48 13 Q55 13 61 24',
  '17 22 L19 7 L28 10 L34 4 L45 2 L55 8 L64 4 L58 17 L63 22'][j]
 p(K,crown)
 const side=[
  '15 22 Q21 11 31 10 L26 7 L40 7 L55 4 L65 8 L56 6 L44 10 L54 16 L56 19',
  '16 22 L24 13 L33 11 L25 9 L36 6 L18 4 L10 8 L19 3 L43 5 L40 10 L54 14 L55 21',
  '16 23 Q23 14 33 10 L30 8 L55 3 L68 7 L66 12 L62 7 L55 7 L44 13 L54 15 L59 23',
  '19 22 L21 9 L28 12 L36 5 L44 4 L54 11 L61 7 L56 17 L60 21'][j]
 p(V,side)
 const fold=[
  '25 18 L28 12 L39 10 L35 8 L54 5 L47 9 L43 11 L51 16',
  '26 16 L36 11 L33 9 L43 5 L40 12 L52 14 L54 17',
  '24 18 L37 11 L37 8 L52 5 L47 8 L38 12 L52 16',
  '26 18 L28 13 L38 7 L45 5 L54 14 L48 13 L55 18'][j]
 p(S,fold)
 l(U,1,['18 18 Q21 12 34 10 L27 7 L43 7','19 18 L25 14 L35 11 L26 9 L37 6','20 19 L33 11 L32 8 L51 5','21 18 L22 12 L28 14 L36 7 L42 5'][j])
 if(j===0){l(U,1,'44 7 L55 4 L61 6');l(Y,1,'67 8 L67 13');spark(g,67,15,2)}
 if(j===1){l(Y,1,'10 8 L10 13');spark(g,10,15,2)}
 if(j===2){l(Y,1,'66 14 L66 17');e(Y,66,18,2);d(F,66,17)}
 p(B,'15 19 Q33 13 54 15 L59 21 L13 24')
 p(j===2?P:O,'17 18 Q32 14 55 16 L56 18 L30 18 L16 22')
 l(Y,1,'19 18 Q34 14 54 16')
 spark(g,[38,40,41,42][j],[10,10,10,11][j],2)
 d(F,26,14);d(Y,47,13);d(F,32,12);d(U,50,14)
 const brim=[
  '4 29 Q14 19 37 17 Q60 15 75 23 L73 27 Q45 19 20 26 L6 31',
  '3 24 C16 19 55 12 74 25 L71 29 Q38 20 9 29 L5 28',
  '6 29 C17 19 44 14 68 20 L76 17 L71 25 Q63 28 50 24 L29 24 L7 31',
  '4 21 Q13 23 29 19 L55 17 Q68 17 74 26 L69 29 Q42 20 9 28'][j]
 p(K,brim)
 p(V,['6 28 Q19 18 38 18 Q61 16 73 23 L72 25 Q53 20 37 21 L18 24',
 '5 25 Q41 13 67 22 L72 27 Q44 19 13 26 L7 27',
 '9 28 Q23 18 45 18 L66 21 L74 19 Q69 26 53 23 L34 22 L18 25',
 '6 22 Q14 26 31 20 L56 18 Q66 19 72 25 L68 27 Q39 19 13 26'][j])
 l(U,1,['7 27 Q27 15 55 19','8 24 Q30 17 58 20','12 26 Q36 14 59 21','10 24 Q32 22 52 19'][j])
 const x=[51,43,54,32][j]
 e(K,x,18,5.5,5.6);e(B,x,18,4.8,4.5)
 spark(g,x,18,4)
 if(j===1||j===3){d(I,x,18);d(C,x+1,18);d(A,x,19)}
}
function locks(g,j,shadow,tint){
 const {d,e,p,l}=g
 const shape=[
  '22 21 L48 17 Q58 24 60 33 L67 36 L63 37 Q69 43 75 39 L71 46 L64 49 L71 51 L66 55 L59 54 L64 59 Q56 62 48 54 L42 60 L30 52',
  '19 20 L48 17 Q57 19 60 33 Q67 44 73 31 Q78 46 63 45 L71 48 Q70 53 57 51 Q73 59 63 63 L52 60 L43 55 L34 59',
  '19 24 L45 18 Q57 20 61 30 Q72 31 68 41 Q75 40 73 49 Q67 56 60 52 Q61 62 51 60 L47 64 L34 60',
  '19 21 L49 19 Q64 21 63 38 Q68 42 74 35 Q73 45 65 47 L72 49 Q65 57 56 53 L58 58 L47 62 L37 56'][j]
 p(K,shape)
 p(shadow,'24 23 L48 20 Q53 23 59 34 L63 36 L62 39 Q67 45 70 43 Q68 48 58 46 L65 50 L58 49 L53 54 L41 55')
 p(I,'35 22 L50 22 L58 35 L64 38 L60 38 L66 43 Q61 44 57 40 L57 44 L51 42 L54 51 L41 54')
 p(F,'42 23 L51 23 Q53 35 62 37 L57 37 Q61 41 66 43 L59 42 L55 38 L52 41 L43 34')
 if(j===2){
   for(const [x,y,r] of [[57,30,6],[62,36,6],[55,43,8],[66,46,6],[54,53,6]]){
     e(shadow,x,y,r);e(I,x,y-1,r-1);e(F,x-1,y-2,r-2);l(tint,1,[x+1,y-2,x+2,y,x,y+1])
   }
 }else{
   p(I,['48 38 Q58 49 70 42 Q67 48 59 48 L67 52 L59 53 L54 51 L59 58 Q51 59 45 53',
   '49 35 Q63 50 73 35 Q72 43 60 43 L67 49 L58 47 L54 53 L63 59 L55 59 L46 53',
   '',
   '50 34 Q65 49 72 39 Q71 44 60 47 L68 49 L60 51 L55 49 L55 55 L47 52'][j])
   l(F,2,j===1?'55 36 Q64 47 71 39':'55 42 Q63 47 68 44')
   l(F,1,'51 46 L56 49 L61 50');l(shadow,1,'47 47 Q51 50 55 51')
 }
}
function beard(g,j,shadow,tint){
 const {p,d,l,e}=g
 const beard=[
 '17 45 Q18 55 13 56 L18 57 L15 61 L23 60 L21 65 L29 64 L31 69 L36 65 L41 68 L42 64 L48 64 L47 61 L54 58 Q49 51 51 40 L36 41',
 '17 45 Q17 55 15 57 L20 56 L15 62 L24 60 L21 67 L32 63 L31 70 L42 63 L45 65 L55 51 L51 43 L31 42',
 '15 45 Q11 56 16 58 Q13 62 23 64 Q27 71 36 67 Q42 71 46 65 Q55 64 52 58 L57 52 L48 40',
 '17 43 L12 57 L18 56 L18 61 L27 61 L27 67 L35 63 L38 67 Q52 64 56 52 L49 42 L34 43'][j]
 p(K,beard)
 p(shadow,'17 46 L47 41 L51 54 L46 60 L42 59 L39 64 L34 62 L32 67 L30 62 L24 63 L25 59 L18 59 L21 56 L16 55')
 p(I,'19 45 L49 42 L45 49 L52 54 L45 53 L43 59 L38 57 L36 63 L32 60 L28 61 L26 57 L20 58 L23 54 L17 54')
 p(F,'20 48 L39 45 L42 48 L47 52 L42 51 L44 56 L37 54 L34 59 L31 57 L27 59 L27 55 L20 56 L24 52 L18 53')
 if(j===1){p(I,'27 56 Q39 54 43 51 L38 62 L34 66 L35 61 L25 63');l(F,1,'37 55 L36 59 L31 60')}
 if(j===2){
   for(const [x,y,r] of [[22,58,5],[31,62,6],[40,60,6],[45,54,6]]){
     e(shadow,x,y,r);e(I,x-1,y-1,r-1);e(F,x-1,y-2,r-2)
     l(tint,1,[x+1,y-1,x+2,y+1,x,y+2])
   }
   e(B,35,61,4,2);l(Y,1,'32 60 L38 60');d(F,36,61)
 }
 if(j===3){p(F,'23 53 L32 53 L32 60 L28 65 L28 59 L21 60');l(shadow,1,'36 56 L34 61 L39 58')}
 l(tint,1,'30 53 L31 55 L33 57');l(I,1,'25 54 L24 56 L28 55')
}
function face(g,j,shadow,tint){
 const {p,l,e,d}=g,deep=j===2?S:B,skin=j===2?R:O,warm=j===2?O:Y
 const far=[21,20,22,21][j],near=[34,33,36,34][j]
 const ey=[35,34,35,35][j],r= j===2?1:0
 const temple=j===1?42:j===2?47:45
 // Warm, asymmetric human cheek and ear at the eye line.
 e(deep,34,34,20+j%2,16.5)
 e(skin,32,35,17+r,15)
 e(warm,28,34,13+r,13)
 p(warm,'14 35 L16 26 L26 23 L37 24 L35 28 L42 34 L36 39 L39 44 L32 45 L21 43 L17 39')
 p(skin,'14 34 L19 24 L38 22 L44 29 L28 27 L23 31 L20 30')
 e(deep,temple+4,38,5.2,6.8);e(skin,temple+4,38,4.2,5.7)
 e(warm,temple+4,37,3.5,4.7)
 l(B,1,[temple+2,37,temple+4,35,temple+6,37,temple+3,39,temple+4,40])
 d(F,temple+5,34);e(O,temple+4,43,2,2.4)
 if(j===1||j===2){e(B,temple+5,45,2.7,2.3);e(Y,temple+5,45,1.8,1.7);d(F,temple+4,44)}
 p(shadow,'35 23 L50 22 L54 30 L51 28 L51 33 L46 31 L46 39 L49 43 L46 47 L48 53 L43 52 L38 43 L40 34')
 p(I,'34 24 L50 22 L52 29 L46 28 L44 34 L44 42 L46 46 L42 43 L41 46 L39 40')
 p(F,'35 23 L47 23 L51 27 L45 26 L45 30 L43 30 L43 36 L41 34 L41 39 L38 35 L39 31')
 l(I,1,'43 29 L47 25 L49 26')
 e(j===2?R:P,near+2,41,5,2.5);d(j===2?Y:F,near+3,40);d(O,near+1,42)
 // Two small eyes, a lit cheek and short laugh lines under the outer eye.
 const smile=j===1
 for(const [x,small] of [[far,true],[near,false]]){
   const spread=small?2.9:3.9
   e(skin,x,ey+.8,spread+1.3,3.6)
   if(smile&&!small){
     e(F,x,ey,3.3,1.6);l(K,1,[x-3,ey+1,x-1,ey-1,x+2,ey-1,x+3,ey+1])
     l(K,1,[x-1,ey,x+1,ey])
   }else{
     e(F,x,ey,spread,small?2.6:3.1)
     e(K,x-.6,ey+.2,small?1.5:1.9,small?2.1:2.6)
     d(F,x-1,ey-1);d(j===2?O:A,x,ey+1)
     l(B,1,[x-spread,ey-1,x-1,ey-3,x+2,ey-2])
   }
   if(small){
     p(shadow,[x-5,ey-4,x-4,ey-7,x+1,ey-8,x+4,ey-5,x+3,ey-3,x,ey-5])
     p(F,[x-5,ey-5,x-3,ey-8,x+1,ey-8,x+3,ey-5,x,ey-6])
   }else{
     p(shadow,[x-6,ey-3,x-4,ey-7,x-2,ey-6,x+2,ey-9,x+7,ey-7,x+5,ey-5,x+8,ey-4,x+3,ey-2,x,ey-4])
     p(F,[x-6,ey-4,x-4,ey-8,x-3,ey-7,x+2,ey-9,x+6,ey-7,x+3,ey-6,x+6,ey-5,x+1,ey-5,x-2,ey-6])
     l(B,1,[x-1,ey+4,x+2,ey+4,x+4,ey+3])
     d(B,x+5,ey+1);d(O,x+6,ey+2)
   }
 }
 // The beard surrounds an exposed mouth, whose left corner stays at (21,49).
 beard(g,j,shadow,tint)
 p(B,'18 43 Q20 40 28 43 L33 47 L29 53 L23 53 L18 50')
 p(K,'20 47 Q26 44 33 46 L29 51 L24 52 L20 50')
 l(F,1,'22 47 L26 47 L29 46')
 l(P,1,'22 50 L25 51 L28 50');d(R,21,49);d(K,22,49)
 // White moustache with a raised fork at the smile.
 p(shadow,'25 42 Q31 39 37 44 L42 43 L39 47 L43 48 L37 51 L31 48 L28 45 L24 45')
 p(F,'25 42 Q31 40 36 44 L40 44 L38 46 L41 47 L36 48 L29 44 L26 44')
 l(I,1,'29 42 L34 46 L38 46')
 p(I,'13 43 L20 42 L24 44 L21 47 L17 48 L13 47 L10 44')
 p(F,'11 43 L15 44 L21 41 L24 44 L19 45 L16 47 L13 46')
 // A rounded peach nose with a short bridge, never a pointed bill.
 e(deep,23,42,5.3,3.7);e(skin,23,41,5.1,3.6);e(O,22,41,4,3)
 e(warm,22,40,3.3,2.1);d(F,20,40);d(F,21,39);d(P,24,42)
 l(deep,1,'25 43 L27 42');l(O,1,'25 36 L24 39 L26 40')
 if(j===2){d(B,30,40);d(B,32,41);d(B,29,42)}
 g.marks.farEye=[far,ey];g.marks.nearEye=[near,ey];g.marks.ear=[temple+4,38]
 g.marks.nose=[23,41];g.marks.mouth=[21,49];g.marks.face=[40,36]
}
export function render(j){
 const g=art(),shadow=[A,V,N,V][j],tint=[C,U,C,U][j]
 locks(g,j,shadow,tint)
 face(g,j,shadow,tint)
 hat(g,j)
 g.outline()
 return g
}

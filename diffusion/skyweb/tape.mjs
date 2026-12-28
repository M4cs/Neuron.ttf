// This code expands user-supplied numbers into random text. It has no model
// parameters, learned decisions, positional tokens, colors or image data.
export function makeTape(layout,coarse,fine){
 const alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
 const digits=(number,limit)=>Number.isInteger(number)&&number>=0&&number<=limit
 if(!digits(layout,7)||!digits(coarse,999999999)||!digits(fine,999999999))throw RangeError('Invalid input')
 function stream(seed){
  let x=(seed^0xa5366b4d)>>>0
  function draw(){
   x^=x<<13
   x^=x>>>17
   x^=x<<5
   return alphabet[x>>>27]
  }
  for(let k=0;k<5;k++)draw()
  return draw
 }
 const large=stream(coarse),small=stream(fine)
 let result=alphabet[layout]
 // Every row of the text protocol carries 24 groups of one coarse and
 // two fine pairs followed by 48 fine pairs. Advance both streams at
 // every draw so a single seed agrees with the author's reference tape.
 for(let row=0;row<16;row++){
  for(let j=0;j<120;j++){
   const a=large()+large(),b=small()+small()
   result+=j<72&&j%3===0?a:b
  }
 }
 return result
}
export function lineFor({prompt,layout,coarse,fine}){
 return prompt+'|'+makeTape(layout,coarse,fine)+'.'
}

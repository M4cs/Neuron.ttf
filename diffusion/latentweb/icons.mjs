const paths = {
  script:'M13 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V10ZM13 3v7h7M8 14h8m-8 3h5',
  download:'M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4',
  play:'M7 4v16l13-8Z',
  restart:'M4 10a8 8 0 1 1 1 7M4 4v6h6',
  stop:'M7 5h3v14H7zm7 0h3v14h-3z',
  left:'m15 5-7 7 7 7',
  right:'m9 5 7 7-7 7',
  lift:'M6 18 18 6M7 6h11v11',
  copy:'M9 9h11v12H9zM5 16H3V3h12v2',
  enter:'M20 5v10H4m5-5-5 5 5 5',
  shuffle:'M3 6h3c6 0 6 12 12 12h3m-4-4 4 4-4 4M3 18h3c2 0 3-1 4-3m4-6c1-2 2-3 4-3h3m-4-4 4 4-4 4',
  book:'M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1ZM12 6v14',
  text:'m6 7-5 5 5 5m12-10 5 5-5 5M15 4 9 20',
  art:'M3 3h8v8H3zm10 0h8v8h-8zM3 13h8v8H3zm10 0h8v8h-8z',
  search:'M18 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 5 5',
  close:'m5 5 14 14M5 19 19 5',
  check:'m4 13 5 5L20 6',
  link:'m9 15 6-6M7 11l-3 3a4 4 0 0 0 6 6l3-3m4-4 3-3a4 4 0 0 0-6-6l-3 3',
  resize:'M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5',
  shrink:'M9 4v5H4m16 0h-5V4M4 15h5v5m6 0v-5h5',
  arrow:'M4 12h16m-6-6 6 6-6 6',
  back:'M20 12H4m6-6-6 6 6 6',
  plus:'M4 12h16m-8-8v16',
  down:'m6 9 6 6 6-6',
}
export function icon(name) {
  if (!(name in paths)) throw Error('Unknown icon '+name)
  return '<svg viewBox="0 0 24 24" fill="'+(['play','stop'].includes(name)?'currentColor':'none')+'" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="'+paths[name]+'"/></svg>'
}

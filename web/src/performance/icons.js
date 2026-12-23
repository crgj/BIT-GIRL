const shapes={
 coat:'M12 2 3 7v10l9 5 9-5V7L12 2ZM3 7l9 5 9-5M12 12v10M7.5 4.5l9 5V15',
 clean:'M3 9V4h5m8 0h5v5m0 6v5h-5m-8 0H3v-5M9 12a3 3 0 1 0 6 0 3 3 0 1 0-6 0',
 arrow:'M6 18 18 6M7 6h11v11',
 camera:'M2 8h4l2.5-3h7L18 8h4v12H2Z M16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
 expand:'M3 9V3h6M15 3h6v6M3 15v6h6M15 21h6v-6',
 sliders:'M3 6h9m4 0h5M3 12h4m4 0h10M3 18h10m4 0h4M12 4v4m-5 2v4m10 2v4',
 focus:'M3 8V4h4m10 0h4v4M3 16v4h4m10 0h4v-4M16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
 plus:'M5 12h14M12 5v14',minus:'M5 12h14',close:'m6 6 12 12M18 6 6 18',
 orbit:'M16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0M6 9c-8 2-5 6 2 6s14-2 14-5c0-1-1-2-3-2M17 5l2 3-3 2',
 prev:'M5 5v14M19 5v14L8 12Z',next:'M19 5v14M5 5v14l11-7Z',
 play:'M7 4.5v15L20 12Z',pause:'M6.5 5h3.6v14H6.5ZM14 5h3.6v14H14Z',
 loop:'M20 8a4 4 0 0 0-4-3H7a4 4 0 0 0-4 4v2m17-7v4h-4M4 16a4 4 0 0 0 4 3h9a4 4 0 0 0 4-4v-2M4 20v-4h4',
 down:'M6 9l6 6 6-6',
}
export function icon(el,id=el.dataset.icon){
 el.dataset.icon=id
 el.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+shapes[id]+'"/></svg>'
}

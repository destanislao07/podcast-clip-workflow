import React, {useCallback, useEffect, useRef, useState} from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, cancelRender, continueRender, delayRender,
  interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export const landscapeFormat = {width: 1920, height: 1080, fps: 30};
export const navy = '#142B3C';
export const deep = '#0A1824';
export const gold = '#DDB879';
export const yellow = gold; // Existing episode artwork imports this name.
export const cream = '#F4EFDF';
export const silver = '#BBC8C5';
export const accentInk = '#254B52';
export const serif = 'Georgia, "Times New Roman", serif';
export const small = {fontSize:18, fontWeight:700, letterSpacing:1.6, textTransform:'uppercase'};
export const abs = (left, top, extra = {}) => ({position:'absolute', left, top, ...extra});
export const move = (frame, start, end, from=0, to=1) => interpolate(frame, [start,end], [from,to], {
  extrapolateLeft:'clamp', extrapolateRight:'clamp', easing:Easing.bezier(.25,.75,.27,1),
});

const gridWidth = 1280;
const gridHeight = 720;
const footerTop = 588;
const stripTop = 606;
const stripHeight = 73;
const sans = '"Podcast DM Sans", Arial, sans-serif';
let sansReady;

export function LandscapeStage({children}) {
  const {width} = useVideoConfig();
  const [fontHandle] = useState(() => delayRender('Load the local podcast typeface'));
  useEffect(() => {
    if (!sansReady) {
      const face = new FontFace('Podcast DM Sans',`url("${staticFile('fonts/dm-sans.woff2')}")`,{weight:'100 1000'});
      sansReady = face.load().then(loaded => document.fonts.add(loaded));
    }
    sansReady.then(() => continueRender(fontHandle), cancelRender);
  },[fontHandle]);
  return <div style={abs(0,0,{width:gridWidth,height:gridHeight,overflow:'hidden',
    fontFamily:sans,transformOrigin:'top left',transform:`scale(${width/gridWidth})`})}>{children}</div>;
}

export function Masthead({right}) {
  return <div style={abs(48,29,{right:48,display:'flex',justifyContent:'space-between',alignItems:'center',paddingBottom:14,color:cream})}>
    <div style={{display:'flex',gap:13,alignItems:'center',fontSize:25,letterSpacing:-.65,fontFamily:serif}}>
      <span style={{width:6,height:21,borderLeft:'3px solid '+gold,borderRight:'1px solid '+gold}}/>The Real Estate Standard
    </div>
    <div style={{...small,fontSize:15,letterSpacing:2.6,color:'#D7C7A6'}}>{right}</div>
    <div style={abs(0,undefined,{right:0,bottom:0,height:1,
      background:'linear-gradient(90deg,#C7AB72,#77857F 36%,#40525C)'})}/>
  </div>;
}

function stripTiles(tiles) {
  const gap = 5;
  const weights = tiles.map(tile => tile.lead ? 1.22 : 1);
  const sum = weights.reduce((a,b) => a+b,0);
  const unit = Math.min(111,(480-gap*(tiles.length-1))/sum);
  let x = 1243-(unit*sum+gap*(tiles.length-1));
  return tiles.map((tile,i) => {
    const w = unit*weights[i];
    const view = {...tile,x,y:stripTop+stripHeight,w,h:stripHeight,crop:tile.stripCrop ?? tile.crop};
    x += w+gap;
    return view;
  });
}

// crop is a source-pixel box [left, top, right, bottom]. y is the destination tile's bottom.
function paintTile(ctx, frame, tile) {
  const [left,top,right,bottom] = tile.crop;
  const ratio = tile.w/tile.h;
  const h = Math.min(bottom-top, (right-left)/ratio);
  const w = h*ratio;
  ctx.drawImage(frame,left+(right-left-w)/2,top+(bottom-top-h)/2,w,h,
    tile.x,tile.y-tile.h,tile.w,tile.h);
}

function LiveTiles({src,start,tiles}) {
  const canvas = useRef(null);
  const currentTiles = useRef(tiles);
  currentTiles.current = tiles;
  const {width,height} = useVideoConfig();
  const draw = useCallback(frame => {
    if (!canvas.current) return;
    const ctx = canvas.current.getContext('2d');
    ctx.setTransform(width/gridWidth,0,0,height/gridHeight,0,0);
    ctx.clearRect(0,0,gridWidth,gridHeight);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';
    for (const tile of currentTiles.current) paintTile(ctx,frame,tile);
  },[width,height]);
  return <>
    <OffthreadVideo muted src={src} trimBefore={start} onVideoFrame={draw}
      style={abs(0,0,{width:1,height:1,opacity:0})}/>
    <canvas ref={canvas} width={width} height={height}
      style={abs(0,0,{width:gridWidth,height:gridHeight,zIndex:2})}/>
  </>;
}

export function LandscapePanel({start=0,src,title,episode,tiles,cameras,artwork,caption,children}) {
  const f = useCurrentFrame();
  const onArt = Boolean(artwork);
  const hasCrops = tiles.some(tile => tile.crop);
  if (cameras == null && (hasCrops || onArt) &&
      !tiles.every(tile => tile.h>0 && tile.w>0 && tile.crop?.length===4)) {
    throw new Error('Supply each live tile with w, h and a source crop [left, top, right, bottom].');
  }
  const views = onArt ? stripTiles(tiles) : tiles;
  return <AbsoluteFill style={{color:cream,fontFamily:sans,background:'radial-gradient(ellipse at 8% -10%,#264450 0%,#172F40 35%,#101F30 66%,#0B1826 100%)'}}>
    {cameras ?? (hasCrops ? <LiveTiles src={src} start={start} tiles={views}/> :
      <OffthreadVideo muted src={src} trimBefore={start} style={abs(0,0,{width:gridWidth,height:gridHeight})}/>)}
    <Masthead right={episode}/>
    <div style={abs(48,83,{fontFamily:serif,fontSize:50,letterSpacing:-2.2,lineHeight:1.05})}>{title}</div>
    {onArt && <div style={abs(0,0,{width:gridWidth,height:footerTop,overflow:'hidden',zIndex:1})}>{artwork}</div>}
    {(onArt || caption!=null) && <div style={abs(0,footerTop,{right:0,bottom:0,zIndex:1,
      background:'linear-gradient(103deg,#152B39,#10222F 48%,#0A1824)',borderTop:'1px solid #71817C'})}>
      <div style={abs(40,0,{right:onArt&&views.length?gridWidth-views[0].x+28:40,bottom:0,
        display:'flex',alignItems:'center',justifyContent:onArt?'flex-start':'center',textAlign:onArt?'left':'center',
        fontSize:onArt?34:43,lineHeight:1.13,letterSpacing:-.8,fontWeight:620})}>{caption}</div>
    </div>}
    {views.map(({x,y,w,name,shortName,lead})=><div key={name} style={abs(x,y,{width:w,zIndex:3})}>
      <div style={{height:1,background:'#647679'}}/>
      {lead && <div style={abs(0,0,{width:onArt?w:Math.min(w,move(f,0,18,19,89)),height:3,background:gold})}/>}
      <div style={{fontSize:onArt?15:lead?23:19,marginTop:onArt?3:lead?10:5,whiteSpace:'nowrap',
        color:lead||onArt?cream:silver,fontWeight:lead?650:500,letterSpacing:lead?-.3:.1}}>
        {onArt ? shortName ?? name : name}
      </div>
    </div>)}
    {children}
  </AbsoluteFill>;
}

export const torn = 'polygon(0 0,100% 0,100% 99%,98% 99.4%,95% 98.7%,91% 99.8%,88% 99%,83% 100%,79% 99.5%,76% 98.8%,71% 99.9%,65% 99.2%,60% 100%,56% 99.3%,51% 99.9%,46% 99%,41% 99.8%,36% 99.1%,30% 100%,25% 99.1%,20% 99.7%,15% 99%,11% 100%,6% 99.3%,0 99.7%)';

export function Marker({children, delay=14}) {
  const f = useCurrentFrame();
  const width = move(f,delay,delay+22)*100;
  return <span style={{position:'relative',display:'inline-block'}}>
    <span style={{position:'absolute',left:-3,right:-4,top:'17%',bottom:'2%',background:yellow,transform:'rotate(-.7deg)',clipPath:'inset(0 ' + (100-width) + '% 0 0)'}}/>
    <span style={{position:'relative'}}>{children}</span>
  </span>;
}

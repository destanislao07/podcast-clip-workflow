import React from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, interpolate, useCurrentFrame} from 'remotion';

export const navy = '#102447';
export const deep = '#0B1B35';
export const yellow = '#FFDA35';
export const cream = '#F8F5EB';
export const silver = '#B8C8D9';
export const accentInk = '#233B50';
export const serif = 'Georgia, "Times New Roman", serif';
export const small = {fontSize: 18, fontWeight: 700, letterSpacing: 1.6, textTransform: 'uppercase'};
export const abs = (left, top, extra = {}) => ({position: 'absolute', left, top, ...extra});
export const move = (frame, start, end, from = 0, to = 1) => interpolate(frame, [start, end], [from, to], {
  extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(.25,.75,.27,1),
});

export function Masthead({right}) {
  return <div style={abs(48,32,{right:48,display:'flex',justifyContent:'space-between',alignItems:'center',paddingBottom:14,borderBottom:'1px solid #70809A',color:cream})}>
    <div style={{display:'flex',gap:12,alignItems:'center',fontSize:23,fontFamily:serif}}><div style={{background:yellow,width:7,height:23}}/>The Real Estate Standard</div>
    <div style={small}>{right}</div>
  </div>;
}

export function LandscapePanel({start=0, src, title, episode, tiles}) {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background:navy,color:cream}}>
    <OffthreadVideo muted src={src} trimBefore={start} style={{width:1280,height:720}}/>
    <Masthead right={episode}/>
    <div style={abs(48,91,{fontFamily:serif,fontSize:62,letterSpacing:-2,lineHeight:1.1})}>{title}</div>
    {tiles.map(({x,y,w,name,lead})=><div key={name} style={abs(x,y,{width:w})}>
      <div style={{height:lead?4:1,width:lead?move(f,0,16,72,w):w,background:lead?yellow:'#7890AA'}}/>
      <div style={{fontSize:lead?25:21,marginTop:9,color:lead?cream:silver,fontWeight:lead?700:400}}>{name}</div>
    </div>)}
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

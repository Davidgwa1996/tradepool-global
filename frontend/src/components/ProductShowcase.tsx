"use client";
import {useEffect,useState} from 'react';
import {AnimatePresence,motion,useReducedMotion} from 'motion/react';
import {SHOWCASE_IMAGES} from '@/lib/showcase-images';
export const SHOWCASE = SHOWCASE_IMAGES.map(({title,slug})=>[title,slug] as const);
/** A single uninterrupted sequence of product imagery. The next frame fades in before the previous fades out. */
export default function ProductShowcase(){
 const reduce=useReducedMotion();
 const [index,setIndex]=useState(0);
 useEffect(()=>{
  if(reduce)return;
  const id=window.setInterval(()=>setIndex(v=>(v+1)%SHOWCASE_IMAGES.length),5100);
  return ()=>window.clearInterval(id);
 },[reduce]);
 useEffect(()=>{
  // Preload adjacent frames to avoid flashes or blank white panels on transitions.
  if(typeof window==='undefined')return;
  for(const offset of [0,1,2]){
   const next=SHOWCASE_IMAGES[(index+offset)%SHOWCASE_IMAGES.length];
   const picture=new window.Image();picture.src=next.image;
  }
 },[index]);
 const item=SHOWCASE_IMAGES[index];
 return <div className="showcase-shell" aria-label="Rotating photographs from the TradePool product catalogue">
  <div className="showcase-canvas">
   <AnimatePresence initial={false} mode="sync">
    <motion.div key={item.slug} className="showcase-frame" initial={reduce?false:{opacity:0,scale:.86}} animate={{opacity:1,scale:1.045}} exit={reduce?{}:{opacity:0,scale:.90}} transition={{duration:reduce?0:1.2,ease:[.22,1,.36,1]}}>
     {/* Plain image ensures eager download and avoids optimiser/loading-frame white blanks. */}
     {/* eslint-disable-next-line @next/next/no-img-element */}
     <img src={item.image} alt={item.title} className="showcase-image" loading="eager" decoding="async"/>
     <div className="showcase-shade"/>
    </motion.div>
   </AnimatePresence>
   <div className="showcase-copy" aria-live="off">
     <span className="showcase-eyebrow">EXPLORE THE MARKETPLACE</span>
     <AnimatePresence mode="wait" initial={false}>
       <motion.p key={item.slug} initial={reduce?false:{opacity:0,y:12}} animate={{opacity:1,y:0}} exit={reduce?{}:{opacity:0,y:-8}} transition={{duration:reduce?0:.4}} className="showcase-title">{item.title}</motion.p>
     </AnimatePresence>
   </div>
   <span className="showcase-kicker">FIND <i/> POOL <i/> FULFIL</span>
  </div>
  <p className="showcase-note">Realistic product illustrations · Availability is verified separately.</p>
 </div>;
}

"use client";
import Link from "next/link";
import {useEffect,useRef,useState} from "react";
import {AnimatePresence,motion,useReducedMotion} from "motion/react";
import {ArrowLeft,ArrowRight,Pause,Play,ArrowUpRight} from "lucide-react";
const STEPS=[
 {image:"select-goods",title:"Choose your goods",caption:"Begin with your business need",description:"Create your account, choose the goods and delivery location, and set your budget using guided options.",live:true},
 {image:"join-pool",title:"Join or create a pool",caption:"Find the right group",description:"View reviewed pools, apply where there is space, or create a new pool for review. Participants' private details stay hidden.",live:true},
 {image:"supplier-packs",title:"The supplier prepares the order",caption:"Terms and quality first",description:"A contracted commercial buyer and qualified supplier agree product specifications, pricing and fulfilment terms.",live:false},
 {image:"ocean-shipping",title:"Goods leave the origin",caption:"Independent logistics providers",description:"The responsible freight provider collects the goods, verifies shipment documents and reports confirmed transport milestones.",live:false},
 {image:"kenya-clearance",title:"Customs and inspection",caption:"Clear requirements, visible progress",description:"The responsible importer, customs agent and inspection providers complete applicable checks and release procedures.",live:false},
 {image:"final-delivery",title:"Receive your products",caption:"Your allocation, your destination",description:"The distribution provider records each participant's allocation and delivers to the agreed business address or collection point.",live:false},
];
const DURATION=5900;
/** Accessible, responsive single-stage visual story. Pauses when offscreen, when hovered,
 * in a background browser tab or with reduced-motion enabled. */
export default function JourneyCarousel(){
 const reduce=useReducedMotion();
 const [index,setIndex]=useState(0);
 const [paused,setPaused]=useState(false);
 const [visible,setVisible]=useState(true);
 const [hovered,setHovered]=useState(false);
 const box=useRef<HTMLElement>(null);
 const advance=(direction:number)=>setIndex(current=>(current+direction+STEPS.length)%STEPS.length);
 useEffect(()=>{
  const element=box.current;
  if(!element || typeof IntersectionObserver==="undefined")return;
  const observer=new IntersectionObserver(([entry])=>setVisible(entry.isIntersecting),{threshold:.25});
  observer.observe(element);
  return()=>observer.disconnect();
 },[]);
 useEffect(()=>{
  if(reduce||paused||hovered||!visible)return;
  const id=window.setInterval(()=>{if(!document.hidden)advance(1)},DURATION);
  return()=>window.clearInterval(id);
 },[reduce,paused,hovered,visible,index]);
 useEffect(()=>{
  for(let offset=0;offset<=1;offset++){
   const img=new window.Image();img.src=`/images/journey-${STEPS[(index+offset)%STEPS.length].image}.webp`;
  }
 },[index]);
 const step=STEPS[index];
 const stageCopy=(<>
   <p className="journey-story-kicker">{step.caption}</p>
   <h3>{step.title}</h3>
   <p className="journey-story-description">{step.description}</p>
 </>);
 return <section ref={box} data-current-stage={index+1} aria-labelledby="journey-heading" className="journey-story-section section-spacing"
  onMouseEnter={()=>setHovered(true)} onMouseLeave={()=>setHovered(false)}>
  <div className="container-wide">
   <div className="journey-story-heading"><span className="eyebrow">A complete view of the journey</span>
    <h2 id="journey-heading" className="heading-display text-4xl sm:text-5xl mt-4">From joining a pool to goods at your door.</h2>
    <p className="text-muted mt-4 text-lg">Explore the entire process, one clear stage at a time.</p>
   </div>
   <div className="journey-story-stage">
    <div className="journey-story-visual" aria-label={step.title}>
      {reduce ? (
        <img key={step.image} src={`/images/journey-${step.image}.webp`}
          alt={`${step.title} — representative business trade stage`}/>
      ) : (
        <AnimatePresence mode="sync" initial={false}>
          <motion.img key={step.image} src={`/images/journey-${step.image}.webp`}
            alt={`${step.title} — representative business trade stage`}
            initial={{opacity:0,scale:1.065,x:26}}
            animate={{opacity:1,scale:1,x:0}}
            exit={{opacity:0,scale:.955,x:-24}}
            transition={{duration:1.0,ease:[.22,.7,.24,1]}}/>
        </AnimatePresence>
      )}
      <span className="journey-story-pill">{step.live?"Marketplace function available":"Planned execution integration"}</span>
    </div>
    <div className="journey-story-info" aria-live="off">
      <span className="journey-story-step">{String(index+1).padStart(2,"0")} / {String(STEPS.length).padStart(2,"0")}</span>
      {reduce ? (
        <div key={step.title}>{stageCopy}</div>
      ) : (
        <AnimatePresence mode="wait" initial={false}>
          <motion.div key={step.title} initial={{opacity:0,y:12}}
            animate={{opacity:1,y:0}} exit={{opacity:0,y:-8}}
            transition={{duration:.36}}>
            {stageCopy}
          </motion.div>
        </AnimatePresence>
      )}
      <div className="journey-story-controls">
       <button type="button" aria-label="Previous journey stage" onClick={()=>advance(-1)}><ArrowLeft size={20}/></button>
       <button type="button" aria-label={paused?"Resume journey slideshow":"Pause journey slideshow"} onClick={()=>setPaused(p=>!p)}>
        {paused||reduce?<Play size={19}/>:<Pause size={19}/>}</button>
       <button type="button" aria-label="Next journey stage" onClick={()=>advance(1)}><ArrowRight size={20}/></button>
      </div>
      <div className="journey-story-dots" aria-label="Select journey stage">
       {STEPS.map((s,i)=><button type="button" key={s.image} aria-label={`Show step ${i+1}: ${s.title}`}
         aria-current={i===index?"step":undefined} className={i===index?"is-current":""}
         onClick={()=>setIndex(i)}/>) }
      </div>
      <Link href="/how-it-works/video" className="journey-story-link">Watch the whole walkthrough <ArrowUpRight size={17}/></Link>
    </div>
   </div>
   <p className="journey-story-disclaimer">The first two stages are available in the marketplace. Supplier execution, customs and delivery require verified commercial integrations before they can be reported as live.</p>
  </div>
 </section>;
}

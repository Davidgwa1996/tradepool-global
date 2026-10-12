"use client";
import Link from "next/link";
import {motion, useReducedMotion, useScroll, useTransform} from "motion/react";
import {ArrowRight} from "lucide-react";
import {useRef} from "react";
import {ROUTE_EXPLANATIONS} from "@/lib/trade-routes";

const PHOTOS=[
  "/images/journey-ocean-shipping.webp",
  "/images/journey-join-pool.webp",
  "/images/journey-kenya-clearance.webp",
  "/images/journey-supplier-packs.webp",
  "/images/journey-select-goods.webp",
];
const EYEBROWS=["GLOBAL SOURCING","KENYAN PROCUREMENT","KENYAN EXPORTS","SUPPLIER OPPORTUNITIES","CONTRACT FULFILMENT"];
/** KGBA-inspired *behaviour*, not copied site assets: staggered scroll reveals and
 * small opposing vertical image motions. Mobile/reduced-motion stays stationary. */
export default function TradeRouteGallery(){
 const reduce=useReducedMotion();
 const ref=useRef<HTMLDivElement>(null);
 const {scrollYProgress}=useScroll({target:ref,offset:["start end","end start"]});
 const down=useTransform(scrollYProgress,[0,1],[-18,18]);
 const up=useTransform(scrollYProgress,[0,1],[18,-18]);
 return <div ref={ref} className="trade-routes-showcase" aria-label="Five ways to trade">
   {ROUTE_EXPLANATIONS.map((route,index)=><motion.article key={route.name}
      className={`route-story-card ${index===4?'route-story-last':''}`}
      initial={reduce?false:{opacity:0,y:30}}
      whileInView={{opacity:1,y:0}}
      viewport={{once:true,amount:.13}}
      transition={{duration:.7,delay:(index%2)*.1,ease:[.2,.75,.25,1]}}>
      <div className="route-story-photo">
       <motion.img src={PHOTOS[index]} alt={`${route.name}: people and products involved in the trade process`}
         loading="lazy" style={reduce?undefined:{y:index%2?up:down}}/>
       <div className="route-story-image-shade" />
       <span className="route-story-index">{String(index+1).padStart(2,"0")} / 05 · {EYEBROWS[index]}</span>
      </div>
      <div className="route-story-body">
       <span className="route-story-kicker">{route.heading}</span>
       <h3>{route.name}</h3>
       <p className="route-story-audience"><strong>For:</strong> {route.audience}</p>
       <p className="route-story-desc">{route.description}</p>
       <Link href={`/trade/new?route=${encodeURIComponent(route.name)}`} className="route-story-action">
         Start {route.name.toLowerCase()} <ArrowRight size={18} aria-hidden="true"/>
       </Link>
      </div>
   </motion.article>)}
 </div>;
}

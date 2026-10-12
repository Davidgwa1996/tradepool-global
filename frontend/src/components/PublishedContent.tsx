"use client";
import {useEffect,useState} from 'react';
type Entry={id:number;title:string;body:string;image_url:string|null};
export default function PublishedContent(){const [items,setItems]=useState<Entry[]>([]);
useEffect(()=>{fetch('/api/backend/api/content/sections',{cache:'no-store'}).then(r=>r.ok?r.json():[]).then(setItems).catch(()=>{})},[]);
if(!items.length)return null;
return <section className="container-wide section-spacing" aria-labelledby="tradepool-news-title"><span className="eyebrow">Latest from TradePool Global</span><h2 id="tradepool-news-title" className="heading-display text-4xl mt-3">News, trade knowledge and updates.</h2><div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5 mt-8">{items.map(s=><article key={s.id} className="soft-card overflow-hidden">{s.image_url&&<img src={s.image_url} alt={s.title} className="w-full h-56 object-cover" loading="lazy"/>}<div className="p-6"><h3 className="font-black text-xl">{s.title}</h3><p className="text-muted text-sm leading-7 mt-3 whitespace-pre-wrap">{s.body}</p></div></article>)}</div></section>}

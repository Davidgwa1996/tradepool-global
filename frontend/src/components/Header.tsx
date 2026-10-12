"use client";
import {useEffect,useState} from 'react';
import Link from 'next/link';
import Image from 'next/image';
import {usePathname} from 'next/navigation';
import {AnimatePresence,motion} from 'motion/react';
import {Menu,X,ArrowUpRight,UserRound} from 'lucide-react';
const navigation=[['Home','/'],['How it works','/how-it-works'],['Trade routes','/routes'],['Explore products','/catalogue'],['Available pools','/pools'],['Create a pool','/pools/new'],['Watch video','/how-it-works/video'],['Help','/faq']];
export default function Header(){
 const[open,setOpen]=useState(false),[account,setAccount]=useState<{display_name:string;role:string}|null>(null),path=usePathname();
 useEffect(()=>{if(!open)return;const close=(e:KeyboardEvent)=>{if(e.key==='Escape')setOpen(false)};document.addEventListener('keydown',close);return()=>document.removeEventListener('keydown',close)},[open]);
 useEffect(()=>{fetch('/api/backend/api/auth/me',{cache:'no-store'}).then(r=>r.ok?r.json():null).then(setAccount).catch(()=>setAccount(null))},[path]);
 return <><div className="top-line-banner">Independent trade marketplace preview · Banking and logistics integrations are not yet active</div>
 <header className="sticky top-0 z-40 bg-[#fffdfb]/95 border-b border-[#e4e2ed] backdrop-blur-xl">
 <div className="container-wide flex items-center h-[76px] justify-between gap-4">
 <Link href="/" aria-label="TradePool Global — home" className="shrink-0 min-w-0 flex items-center" title="TradePool Global">
  <Image src="/images/tradepool-global-logo.webp" alt="TradePool Global" width={292} height={95} priority className="h-[55px] sm:h-[62px] w-auto max-w-[210px] sm:max-w-[272px] object-contain"/>
 </Link>
 <nav className="hidden 2xl:flex gap-5 items-center text-[13px] font-bold text-[#424764]" aria-label="Main navigation">{navigation.filter(([t])=>!['Create a pool','Watch video'].includes(t)).map(([t,h])=><Link key={h} href={h} aria-current={path===h?'page':undefined} className="hover:text-[#6555d8] focus:text-[#6555d8]">{t}</Link>)}</nav>
 <div className="flex gap-2 items-center"><Link href={account&&(account.role==='admin'||account.role==='owner')?'/owner':account?'/dashboard':'/login'} className="hidden sm:inline-flex border border-[#d9d9e8] rounded-xl px-4 py-3 text-xs font-bold items-center gap-2"><UserRound size={16}/>{account&&(account.role==='admin'||account.role==='owner')?'Owner Centre':account?'Dashboard':'Sign in'}</Link>
 <Link href={account?'/trade/new':'/signup'} className="hidden md:inline-flex btn-primary !py-3 !px-4 !text-xs">{account?'New request':'Get started'} <ArrowUpRight size={16}/></Link>
 <button aria-label={open?'Close menu':'Open menu'} aria-expanded={open} aria-controls="tradepool-mobile-menu" onClick={()=>setOpen(v=>!v)} className="2xl:hidden p-3 rounded-xl hover:bg-[#f4f2ff]">{open?<X/>:<Menu/>}</button></div></div>
 <AnimatePresence>{open&&<motion.nav id="tradepool-mobile-menu" aria-label="Mobile navigation" initial={{height:0,opacity:0}} animate={{height:'auto',opacity:1}} exit={{height:0,opacity:0}} className="2xl:hidden overflow-hidden bg-white border-t border-[#e9e7f0]"><div className="container-wide grid sm:grid-cols-2 gap-2 py-4">{[...navigation,['My dashboard','/dashboard'],...(account&&['admin','owner'].includes(account.role)?[['Owner Control Centre','/owner'],['Manage pools','/admin/pools'],['Manage accounts','/admin/accounts'],['Monitor activity','/admin/activity']]:[]),['My profile','/profile'],[account?'Create a request':'Create account',account?'/trade/new':'/signup']].map(([t,h])=><Link key={t} onClick={()=>setOpen(false)} href={h} aria-current={path===h?'page':undefined} className="rounded-xl px-4 py-3 bg-[#f8f6ff] font-bold text-sm flex justify-between items-center">{t}<ArrowUpRight size={15}/></Link>)}</div></motion.nav>}</AnimatePresence>
 </header></>;
}

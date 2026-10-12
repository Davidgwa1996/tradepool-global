"use client";
import Link from "next/link";
import {AlertTriangle,RotateCcw} from "lucide-react";
export default function ErrorPage({reset}:{error:Error &{digest?:string},reset:()=>void}){return <main className="container-wide py-32 text-center"><AlertTriangle size={50} className="text-[#b47e38] mx-auto"/><h1 className="heading-display text-5xl mt-7">We could not load this view.</h1><p className="text-muted mt-5">No payment or banking action has been performed by this demonstration. You can retry safely or return to the homepage.</p><div className="flex flex-wrap gap-3 justify-center mt-8"><button onClick={reset} className="btn-primary"><RotateCcw size={17}/> Retry page</button><Link href="/" className="btn-secondary">Home</Link></div></main>}

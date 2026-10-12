/** Same-origin BFF. Session token is never returned to browser JavaScript. */
import {NextRequest,NextResponse} from 'next/server';
import {isAllowedMutationOrigin} from '@/lib/request-origin';
export const dynamic='force-dynamic';
type Ctx={params:Promise<{path:string[]}>};
const allow=[
 /^api\/catalogue$/,/^api\/pools$/,/^api\/pools\/mine$/,
 /^api\/pools\/[A-Z0-9-]+$/,/^api\/pools\/[A-Z0-9-]+\/manage$/,/^api\/pools\/[A-Z0-9-]+\/request-to-join$/,/^api\/pools\/[A-Z0-9-]+\/reconfirm$/,
 /^api\/trade-interests$/,/^api\/trade-interests\/mine$/,/^api\/trade-interests\/[A-Z0-9-]+\/matches$/,/^api\/pool-memberships\/mine$/,
 /^api\/pools\/[A-Z0-9-]+\/(withdraw|cancel-proposal|close)$/,
 /^api\/auth\/me$/,/^api\/auth\/profile$/,/^api\/auth\/close-account$/,
 /^api\/notifications\/mine$/,/^api\/notifications\/[0-9]+\/read$/,
 /^api\/content\/sections$/,/^api\/admin\/content\/sections$/,/^api\/admin\/content\/sections\/[0-9]+$/,
 /^api\/admin\/accounts$/,/^api\/admin\/accounts\/[0-9]+\/role$/,/^api\/admin\/audit$/,/^api\/admin\/pools$/,
 /^api\/admin\/overview$/,/^api\/admin\/pending-pools$/,
 /^api\/admin\/pools\/[A-Z0-9-]+\/approve$/,
];
async function go(request:NextRequest,context:Ctx){
 const {path}=await context.params;const selected=path.join('/');
 if(!allow.some(p=>p.test(selected)))return NextResponse.json({detail:'Route unavailable'},{status:404});
 if(!['GET','POST','DELETE','PUT','PATCH'].includes(request.method))return NextResponse.json({detail:'Method unsupported'},{status:405});
 if(request.method!=='GET'){
   if(!isAllowedMutationOrigin(request))return NextResponse.json({detail:'Invalid request origin'},{status:403});
 }
 const base=process.env.API_BASE_URL||'http://localhost:8000';
 const url=new URL(`/${selected}${request.nextUrl.search}`,base);
 const token=request.cookies.get('tradepool_session')?.value;
 const body=request.method==='GET'?undefined:await request.text();
 if(body&&body.length>10000)return NextResponse.json({detail:'Request too large'},{status:413});
 try{
   const res=await fetch(url,{method:request.method,body,headers:{'Content-Type':'application/json',...(token?{Authorization:`Bearer ${token}`}:{})},cache:'no-store',signal:AbortSignal.timeout(15000)});
   const content=await res.text();return new NextResponse(content,{status:res.status,headers:{'Content-Type':'application/json','Cache-Control':'no-store'}});
 }catch{return NextResponse.json({detail:'Marketplace service unavailable'},{status:503});}
}
export async function GET(req:NextRequest,c:Ctx){return go(req,c);}
export async function POST(req:NextRequest,c:Ctx){return go(req,c);}

export async function DELETE(req:NextRequest,c:Ctx){return go(req,c);}
export async function PATCH(req:NextRequest,c:Ctx){return go(req,c);}
export async function PUT(req:NextRequest,c:Ctx){return go(req,c);}

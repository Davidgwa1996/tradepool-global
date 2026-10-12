import {NextRequest,NextResponse} from 'next/server';
import {isAllowedMutationOrigin} from '@/lib/request-origin';
type Ctx={params:Promise<{action:string}>};
export const dynamic='force-dynamic';
const cookieName='tradepool_session';
function allowedOrigin(req:NextRequest){return isAllowedMutationOrigin(req);}
export async function POST(req:NextRequest,ctx:Ctx){
 const {action}=await ctx.params;
 if(!['signup','login','logout'].includes(action))return NextResponse.json({detail:'Not found'},{status:404});
 if(!allowedOrigin(req))return NextResponse.json({detail:'Invalid request origin'},{status:403});
 const upstream=process.env.API_BASE_URL||'http://localhost:8000';
 const token=req.cookies.get(cookieName)?.value;
 if(action==='logout'){
   if(token)await fetch(`${upstream}/api/auth/logout`,{method:'POST',headers:{Authorization:`Bearer ${token}`},cache:'no-store'}).catch(()=>null);
   const res=NextResponse.json({logged_out:true});res.cookies.delete(cookieName);return res;
 }
 const raw=await req.text();if(raw.length>5000)return NextResponse.json({detail:'Request too long'},{status:413});
 try{
   const answer=await fetch(`${upstream}/api/auth/${action}`,{method:'POST',headers:{'Content-Type':'application/json'},body:raw,cache:'no-store',signal:AbortSignal.timeout(15000)});
   const data=await answer.json();if(!answer.ok)return NextResponse.json({detail:data.detail||'Unable to sign in'},{status:answer.status});
   const sessionToken=data.session_token;
   const res=NextResponse.json({account:data.account});
   res.cookies.set(cookieName,sessionToken,{httpOnly:true,secure:process.env.TP_COOKIE_SECURE==='true',sameSite:'lax',path:'/',maxAge:7*24*3600});
   return res;
 }catch{return NextResponse.json({detail:'Service unavailable; try again later'},{status:503});}
}

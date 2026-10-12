/** Lightweight independent frontend-to-backend-to-database readiness probe.
 * Do not expose database URLs, credentials, user information or internal tracebacks.
 */
export const dynamic='force-dynamic';
export async function GET(){
 const base=process.env.API_BASE_URL||'http://localhost:8000';
 try{
  const result=await fetch(new URL('/health/ready',base),{cache:'no-store',signal:AbortSignal.timeout(5000)});
  if(!result.ok)return Response.json({frontend:'ready',backend:'unavailable',database:'not confirmed'},{status:503,headers:{'Cache-Control':'no-store'}});
  const state=await result.json();
  return Response.json({frontend:'ready',backend:'ready',database:state.database==='reachable'?'reachable':'not confirmed',financial_integrations:'disabled'},{headers:{'Cache-Control':'no-store'}});
 }catch{return Response.json({frontend:'ready',backend:'unavailable',database:'not confirmed'},{status:503,headers:{'Cache-Control':'no-store'}})}
}

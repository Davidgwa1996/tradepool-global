import {NextRequest,NextResponse} from 'next/server';
export const dynamic='force-dynamic';
export async function GET(_request:NextRequest,{params}:{params:Promise<{id:string}>}){
 const {id}=await params;
 if(!/^\d+$/.test(id))return new NextResponse('Not found',{status:404});
 try{
  const upstream=await fetch(`${process.env.API_BASE_URL||'http://localhost:8000'}/api/media/${id}`,{signal:AbortSignal.timeout(12000),cache:'no-store'});
  if(!upstream.ok)return new NextResponse('Image unavailable',{status:upstream.status});
  const mime=upstream.headers.get('content-type')||'application/octet-stream';
  if(!['image/jpeg','image/png','image/webp'].includes(mime))return new NextResponse('Invalid media type',{status:502});
  return new NextResponse(await upstream.arrayBuffer(),{status:200,headers:{'Content-Type':mime,'Cache-Control':'public, max-age=300','X-Content-Type-Options':'nosniff'}});
 }catch{return new NextResponse('Image temporarily unavailable',{status:503})}
}

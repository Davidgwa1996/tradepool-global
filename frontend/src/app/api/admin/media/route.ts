import {NextRequest,NextResponse} from 'next/server';
import {isAllowedMutationOrigin} from '@/lib/request-origin';
export async function POST(req:NextRequest){
 if(!isAllowedMutationOrigin(req))return NextResponse.json({detail:'Invalid request origin'},{status:403});
 const token=req.cookies.get('tradepool_session')?.value;
 if(!token)return NextResponse.json({detail:'Sign in first'},{status:401});
 const form=await req.formData();const file=form.get('file');
 if(!(file instanceof File)||file.size>1048576||file.size<1)return NextResponse.json({detail:'Select an image under 1 MB'},{status:413});
 if(!['image/jpeg','image/png','image/webp'].includes(file.type))return NextResponse.json({detail:'JPEG, PNG or WebP only'},{status:415});
 const upload=new FormData();upload.set('file',file);
 try{
  const result=await fetch(`${process.env.API_BASE_URL||'http://localhost:8000'}/api/admin/media`,{method:'POST',headers:{Authorization:`Bearer ${token}`},body:upload,cache:'no-store',signal:AbortSignal.timeout(15000)});
  return new NextResponse(await result.text(),{status:result.status,headers:{'Content-Type':'application/json','Cache-Control':'no-store'}});
 }catch{return NextResponse.json({detail:'Upload service unavailable'},{status:503})}
}

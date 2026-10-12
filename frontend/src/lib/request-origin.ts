import type {NextRequest} from 'next/server';
/** Require exact public origin match for authenticated browser mutations behind Docker / reverse proxies. */
export function isAllowedMutationOrigin(req: NextRequest): boolean {
  const site=req.headers.get('sec-fetch-site');
  if(site==='cross-site')return false;
  const origin=req.headers.get('origin');
  if(!origin)return site==='same-origin'||site==='none';
  const configured=process.env.APP_ALLOWED_ORIGINS||'http://localhost:3000,http://127.0.0.1:3000';
  const allowed=configured.split(',').map(s=>s.trim()).filter(Boolean);
  try{const url=new URL(origin);return ['http:','https:'].includes(url.protocol)&&!url.username&&!url.password&&url.origin===origin&&allowed.includes(origin)}catch{return false}
}

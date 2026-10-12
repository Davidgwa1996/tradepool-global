/** Parse every frontend TS/TSX source with the installed frontend TypeScript compiler.
 * This does not replace tsc --noEmit or next build.
 */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';
const base=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const require=createRequire(path.join(base,'frontend','package.json'));
let ts;try{ts=require('typescript')}catch{console.error('Run `cd frontend && npm install` first.');process.exit(2)}
const root=path.join(base,'frontend','src');let errors=0,files=0;
function visit(p){for(const e of fs.readdirSync(p,{withFileTypes:true})){const f=path.join(p,e.name);if(e.isDirectory())visit(f);else if(/\.tsx?$/.test(f)){files++;const parsed=ts.createSourceFile(f,fs.readFileSync(f,'utf8'),ts.ScriptTarget.Latest,true,f.endsWith('.tsx')?ts.ScriptKind.TSX:ts.ScriptKind.TS);for(const d of parsed.parseDiagnostics){errors++;console.error(f,ts.flattenDiagnosticMessageText(d.messageText,' '))}}}}
visit(root);console.log(`${files} source files parsed, ${errors} syntax errors`);process.exit(errors?1:0);

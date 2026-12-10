// Run every Flyway migration of each service in an in-memory PGlite and read the real schema back.
// node introspect.mjs <backend dir> <out json>
import { PGlite } from '@electric-sql/pglite';
import fs from 'fs';
import path from 'path';

const [BACKEND, OUT] = process.argv.slice(2);
const SERVICES = ['user', 'auth', 'store', 'locker', 'iot', 'order', 'payment', 'loyalty', 'notification', 'assistant'];
const vnum = f => parseInt(f.match(/^V(\d+)__/)[1], 10);
const out = {};

for (const s of SERVICES) {
  const db = new PGlite();
  const mig = path.join(BACKEND, `${s}-service`, 'src', 'main', 'resources', 'db', 'migration');
  const yml = fs.readFileSync(path.join(BACKEND, `${s}-service`, 'src', 'main', 'resources', 'application.yml'), 'utf8');
  const m = yml.match(/default-schema:\s*(\w+)/);
  const schema = m ? m[1] : 'public';
  await db.exec(`CREATE SCHEMA IF NOT EXISTS "${schema}"; SET search_path TO "${schema}";`);
  const vectorCols = {};
  for (const f of fs.readdirSync(mig).filter(f => f.endsWith('.sql')).sort((a, b) => vnum(a) - vnum(b))) {
    let sql = fs.readFileSync(path.join(mig, f), 'utf8');
    if (/vector/i.test(sql)) {
      // pgvector is not bundled: keep the declared type aside, run with real[] and drop vector indexes
      sql = sql.replace(/CREATE EXTENSION[^;]*vector[^;]*;/gi, '');
      for (const mm of sql.matchAll(/CREATE TABLE\s+(?:IF NOT EXISTS\s+)?(\w+)\s*\(([\s\S]*?)\n\);/gi))
        for (const c of mm[2].matchAll(/^\s*(\w+)\s+(vector\(\d+\))/gim)) vectorCols[`${mm[1]}.${c[1]}`] = c[2];
      sql = sql.replace(/\bvector\(\d+\)/gi, 'real[]');
      sql = sql.replace(/CREATE INDEX[^;]*USING\s+(hnsw|ivfflat)[^;]*;/gi, '');
    }
    try { await db.exec(sql); } catch (e) { console.error(`ERROR ${s} ${f}: ${e.message}`); process.exit(1); }
  }
  const q = async (text, params) => (await db.query(text, params)).rows;
  const tables = (await q(`select c.relname from pg_class c join pg_namespace n on n.oid=c.relnamespace
                           where n.nspname=$1 and c.relkind in ('r','p') order by c.relname`, [schema])).map(r => r.relname);
  const info = {};
  for (const t of tables) {
    if (t === 'flyway_schema_history') continue;
    const reg = `"${schema}"."${t}"`;
    const cols = (await q(`select a.attname as name, format_type(a.atttypid, a.atttypmod) as type, a.attnotnull as notnull,
                                  pg_get_expr(d.adbin, d.adrelid) as "default"
                           from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum
                           where a.attrelid=$1::regclass and a.attnum>0 and not a.attisdropped order by a.attnum`, [reg]));
    for (const c of cols) if (vectorCols[`${t}.${c.name}`]) c.type = vectorCols[`${t}.${c.name}`];
    const cons = await q(`select con.contype, con.conname, pg_get_constraintdef(con.oid) as def,
                                 array(select a.attname from unnest(con.conkey) k join pg_attribute a
                                       on a.attrelid=con.conrelid and a.attnum=k) as cols,
                                 cf.relname as ftab,
                                 array(select a.attname from unnest(con.confkey) k join pg_attribute a
                                       on a.attrelid=con.confrelid and a.attnum=k) as fcols,
                                 con.confdeltype as del
                          from pg_constraint con left join pg_class cf on cf.oid=con.confrelid
                          where con.conrelid=$1::regclass order by con.conname`, [reg]);
    const entry = { columns: cols, pk: [], fks: [], uniques: [], checks: [], indexes: [] };
    for (const c of cons) {
      if (c.contype === 'p') entry.pk = c.cols;
      else if (c.contype === 'f') entry.fks.push({ name: c.conname, cols: c.cols, ref: c.ftab, refcols: c.fcols, ondelete: c.del });
      else if (c.contype === 'u') entry.uniques.push({ name: c.conname, cols: c.cols });
      else if (c.contype === 'c') entry.checks.push({ name: c.conname, def: c.def });
    }
    entry.indexes = (await q(`select indexname, indexdef from pg_indexes where schemaname=$1 and tablename=$2 order by indexname`, [schema, t]));
    info[t] = entry;
  }
  out[`${s}_db`] = { service: `${s}-service`, schema, tables: info };
  console.log(`${s}_db: ${Object.keys(info).length} tables`);
  await db.close();
}
fs.writeFileSync(OUT, JSON.stringify(out, null, 1));

const assert = require('node:assert/strict');
const { DatabaseSync } = require('node:sqlite');
const make=()=>{const db=new DatabaseSync(':memory:');db.exec('CREATE TABLE a(id INTEGER PRIMARY KEY,v);CREATE TABLE b(id INTEGER PRIMARY KEY,v);CREATE TABLE marker(id INTEGER)');return db;};
const source=make();const session=source.createSession();source.exec("INSERT INTO a VALUES(1,'x');INSERT INTO b VALUES(1,'y')");
for(const savepoint of [false,true]){
 const target=make();target.exec('BEGIN; INSERT INTO marker VALUES(7)');
 if(savepoint)target.exec('SAVEPOINT apply_boundary');
 const original=new Error('filter failed for b');
 try{target.applyChangeset(session.changeset(),{filter(table){if(table==='b')throw original;return true;}});assert.fail('expected throw');}
 catch(error){assert.equal(error,original);if(savepoint)target.exec('ROLLBACK TO apply_boundary; RELEASE apply_boundary');}
 const a=target.prepare('SELECT count(*) n FROM a').get().n;
 assert.equal(a,savepoint?0:1);assert.equal(target.prepare('SELECT count(*) n FROM b').get().n,0);
 assert.equal(target.prepare('SELECT count(*) n FROM marker').get().n,1);
 target.exec('ROLLBACK');assert.equal(target.prepare('SELECT count(*) n FROM marker').get().n,0);
 console.log(JSON.stringify({savepoint,a,marker_preserved_until_outer_rollback:true,original_error_identity:true}));target.close();
}
source.close();

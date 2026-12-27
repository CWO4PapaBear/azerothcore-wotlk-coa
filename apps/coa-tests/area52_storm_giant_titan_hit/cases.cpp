
int main(){
 for(bool realm:{false,true})for(bool owned:{false,true})for(bool pvp:{false,true})
  for(int skill:{-15,0,10,15})for(float hit:{0.f,3.f,100.f})for(int aura:{0,3,10})
   for(WeaponAttackType attack:{BASE_ATTACK,OFF_ATTACK,RANGED_ATTACK})for(uint32 spell:{0u,123u}){
    Player p;Unit victim;victim.player=pvp;p.realm=realm;p.owned=owned;p.m_modMeleeHitChance=hit;p.m_modRangedHitChance=hit;p.offhandHit=aura;
    float expected=5;int diff=-skill;
    if (!spell&&attack!=RANGED_ATTACK)expected+=19;
    if (!spell&&attack==OFF_ATTACK)expected-=aura+(realm&&owned?5:0);
    expected+=pvp?(diff>0?diff*.04f:diff*.02f):(diff>10?1+(diff-10)*.4f:diff*.1f);
    expected=std::fmax(0.f,std::fmin(60.f,expected-hit));
    assert(std::fabs(p.MeleeSpellMissChance(&victim,attack,skill,spell)-expected)<.0001f);
   }
 Player p;Unit victim;p.owned=true;assert(p.MeleeSpellMissChance(&victim,OFF_ATTACK,0,0)==19);
 p.offhandHit=3;assert(p.MeleeSpellMissChance(&victim,OFF_ATTACK,0,0)==16);
 p.offhandHit=0;p.offhand=false;assert(p.MeleeSpellMissChance(&victim,OFF_ATTACK,0,0)==0);
 p.offhand=true;Spell queued;queued.next=true;p.m_currentSpells[0]=&queued;
 assert(p.MeleeSpellMissChance(&victim,OFF_ATTACK,0,0)==0);
 queued.next=false;assert(p.MeleeSpellMissChance(&victim,OFF_ATTACK,0,0)==19);
 p.m_currentSpells[0]=nullptr;victim.baseMiss=99;assert(p.MeleeSpellMissChance(&victim,OFF_ATTACK,0,0)==60);
 victim.baseMiss=5;manager.info.noMiss=true;assert(p.MeleeSpellMissChance(&victim,BASE_ATTACK,0,123)==0);manager.info.noMiss=false;
 victim.wall=true;assert(p.MeleeSpellMissChance(&victim,RANGED_ATTACK,0,0)==100);victim.wall=false;
 victim.barrier=true;victim.aura.amount=-100;assert(p.MeleeSpellMissChance(&victim,RANGED_ATTACK,0,123)==100);victim.barrier=false;
 p.spellmod=2;assert(p.MeleeSpellMissChance(&victim,OFF_ATTACK,0,123)==3);
 Unit npc;assert(npc.MeleeSpellMissChance(&victim,OFF_ATTACK,0,0)==24);
 p.owned=false;assert(p.MeleeSpellMissChance(&victim,OFF_ATTACK,0,0)==24);
 p.owned=true;p.realm=false;assert(p.MeleeSpellMissChance(&victim,OFF_ATTACK,0,0)==24);
}

#include <cassert>
#include <cstdint>
using int32=std::int32_t;
using AuraRemoveMode=int;
constexpr unsigned SPELL_ATTR1_AURA_UNIQUE=1;
struct SpellInfo{unsigned StackAmount=6;int CalcMaxAuraStacks(void*)const{return StackAmount;}bool HasAttribute(unsigned)const{return false;}};
struct Aura
{
    unsigned m_stackAmount=1,refreshes=0,timers=0,charges=0,updates=0;
    bool removed=false;
    SpellInfo info,*m_spellInfo=&info;
    void*GetCaster(){return nullptr;}
    std::uint8_t GetStackAmount()const{return m_stackAmount;}
    void Remove(int){removed=true;}
    void RefreshSpellMods(){++refreshes;}
    void RefreshTimers(bool){++timers;}
    void SetCharges(unsigned value){charges=value;}
    unsigned CalcMaxCharges()const{return 0;}
    void SetStackAmount(unsigned value){m_stackAmount=value;}
    void SetNeedClientUpdateForTargets(){++updates;}
    bool ModStackAmount(int32,AuraRemoveMode,bool=false);
};
@NATIVE@
int main()
{
    Aura aura;
    for(unsigned hit=2;hit<=85;++hit)
    {
        assert(!aura.ModStackAmount(1,0));
        assert(aura.m_stackAmount==(hit<6?hit:6));
        assert(aura.refreshes==hit-1&&aura.timers==hit-1&&aura.updates==hit-1);
    }
    assert(!aura.removed&&aura.m_stackAmount==6);
    for(unsigned stack=5;stack>0;--stack)
    {
        assert(!aura.ModStackAmount(-1,0));
        assert(aura.m_stackAmount==stack&&aura.refreshes==84&&aura.timers==84);
    }
    assert(aura.ModStackAmount(-1,0)&&aura.removed);
}

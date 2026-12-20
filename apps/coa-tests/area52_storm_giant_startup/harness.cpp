#include <array>
#include <cassert>
#include <string>
#include <type_traits>
using uint32=unsigned;
constexpr int EFFECT_0=0,EFFECT_1=1,SPELLMOD_RANGE=5,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELL_AURA_DUMMY=4;
constexpr uint32 SPELL_ATTR3_SUPPRESS_CASTER_PROCS=1,SPELL_ATTR4_SUPPRESS_WEAPON_PROCS=2;
struct flag96 {unsigned a,b,c;flag96(unsigned x=0,unsigned y=0,unsigned z=0):a(x),b(y),c(z){}};
struct Effect {int Effect=6,EffectIndex=0,MiscValue=0,BasePoints=0,ApplyAuraName=0;flag96 SpellClassMask;};
struct FixtureDuration {uint32 ID=0;int32_t Duration=0;};
struct FixtureDurationStore {FixtureDuration three{27,3000};FixtureDuration const* LookupEntry(uint32 id){assert(id==27);return &three;}} sSpellDurationStore;
struct SpellInfo {
    uint32 SpellFamilyName=0;
    FixtureDuration const* DurationEntry=nullptr;uint32 Id=0,AttributesEx3=0,AttributesEx4=0;std::array<Effect,3> Effects;float Speed=0.0f;uint32 EquippedItemSubClassMask=0;};
bool Area52WindMetadataEnabled=false;
struct Config {
    bool enable=true;std::string model="coa",realm="live";
    template<typename T>T GetOption(char const* key,T) {
        if constexpr(std::is_same_v<T,bool>)return enable;
        else return std::string(key)=="CoA.ClassModel"?model:realm;
    }
} config,*sConfigMgr=&config;
@CONFIG@
constexpr int SPELL_AURA_NONE=0;
@METADATA@
int main() {
    assert(!Area52WindMetadataEnabled);
    for (bool enable:{false,true})
        for (std::string model:{"coa","hero"})
            for (std::string realm:{"live","wildcard"}) {
                config.enable=enable;config.model=model;config.realm=realm;
                OnAfterConfigLoad(false);
                bool expected=enable&&model=="hero"&&realm=="live";
                assert(Area52WindMetadataEnabled==expected);
                for (unsigned id:{812285u,930675u,453313u,53817u,853817u,853818u}) {
                    SpellInfo info;info.Id=id;info.Effects[0].ApplyAuraName=108;
                    info.Effects[0].BasePoints=14;info.Effects[1].BasePoints=-1;
                    ConfigureArea52WindTalents(&info);
                    if (id==812285)assert(info.Effects[1].BasePoints==(expected?4:-1));
                    if (id==930675)assert(info.Effects[0].BasePoints==(expected?2:14));
                    if (id==453313)assert(info.Effects[0].ApplyAuraName==(expected?4:108));
                    if (id==53817||id==853817||id==853818)
                        assert(info.Effects[1].BasePoints==(expected?-3:-1));
                }
            }
    config.enable=false;OnAfterConfigLoad(true);assert(!Area52WindMetadataEnabled);
}

class AuraEffect {};
using AuraEffectHandleModes = unsigned;
struct DamageInfo
{
    unsigned damage;
    unsigned GetDamage() const { return damage; }
};
struct ProcEventInfo
{
    Unit* actor;
    DamageInfo* damage;
    Unit* GetActor() { return actor; }
    DamageInfo* GetDamageInfo() { return damage; }
};
struct BloodCallback
{
    Player* target;
    unsigned caster;
    bool prevented = false;
    Player* GetTarget() { return target; }
    unsigned GetCasterGUID() { return caster; }
    void PreventDefaultAction() { prevented = true; }
    @CHECK@
    @HANDLE@
};
struct TransformCallback
{
    Player* target;
    unsigned caster;
    Player* GetTarget() { return target; }
    unsigned GetCasterGUID() { return caster; }
    @TRANSFORM@
};

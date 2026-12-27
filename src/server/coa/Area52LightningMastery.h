#ifndef AREA52_LIGHTNING_MASTERY_H
#define AREA52_LIGHTNING_MASTERY_H

class Unit;
class ProcEventInfo;

namespace Area52LightningMastery
{
bool IsDamagingCritical(Unit* owner, ProcEventInfo& event);
}

#endif

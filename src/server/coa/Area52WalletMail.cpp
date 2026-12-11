#include "Area52WalletMail.h"
#include "Area52WalletSettlement.h"
#include "Area52WalletSnapshot.h"
#include "AscensionFreePick.h"
#include "DatabaseEnv.h"
#include "Mail.h"
#include "Player.h"
#include "Realm.h"
#include "ScriptMgr.h"
#include "World.h"
#include "WorldSession.h"
#include <limits>

namespace Area52::Wallet
{
MailClaimResult ClaimMailMoney(Player& player, Mail& mail)
{
    if (!AscensionFreePick::Applies(&player) || player.GetSession()->IsBot() || !mail.money)
        return MailClaimResult::Legacy;
    if (player.RequiresWalletRecovery() || mail.receiver != player.GetGUID().GetCounter())
        return MailClaimResult::Rejected;
    Checkout checkout;
    auto prepared = PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(),
        {{0, 0, mail.money}}, checkout);
    if (prepared == CheckoutResult::Legacy)
        return MailClaimResult::Legacy;
    if (prepared != CheckoutResult::Ready)
        return MailClaimResult::Rejected;
    if (mail.money > std::uint32_t(std::numeric_limits<std::int32_t>::max()))
        return MailClaimResult::Rejected;
    std::int32_t credit = mail.money;
    sScriptMgr->OnPlayerMoneyChanged(&player, credit);
    if (credit <= 0)
        return MailClaimResult::Rejected;
    if (std::uint32_t(credit) != mail.money && PrepareSettlement(realm.Id.Realm,
        player.GetSession()->GetAccountId(), {{0, 0, std::uint32_t(credit)}}, checkout) != CheckoutResult::Ready)
        return MailClaimResult::Rejected;
    if (auto cap = sWorld->getIntConfig(CONFIG_TRIAL_MONEY_CAP))
        if (player.GetSession()->IsTrialAccount() && checkout.Plan.Rows[0].After.Value > cap)
            return MailClaimResult::Rejected;
    auto transaction = CharacterDatabase.BeginTransaction();
    transaction->Append("DROP TEMPORARY TABLE IF EXISTS area52_wallet_mail_guard");
    transaction->Append("CREATE TEMPORARY TABLE area52_wallet_mail_guard "
        "(ok TINYINT NOT NULL CHECK (ok=1)) ENGINE=InnoDB");
    auto* claim = CharacterDatabase.GetPreparedStatement(CHAR_UPD_A52_WALLET_MAIL_MONEY);
    claim->SetData(0, mail.messageID);
    claim->SetData(1, player.GetGUID().GetCounter());
    claim->SetData(2, mail.money);
    transaction->Append(claim);
    transaction->Append("INSERT INTO area52_wallet_mail_guard VALUES(IF(ROW_COUNT()=1,1,0))");
    if (!AppendCheckout(transaction, checkout))
        return MailClaimResult::Rejected;
    transaction->Append("DROP TEMPORARY TABLE area52_wallet_mail_guard");
    auto result = CommitSettlement(transaction, checkout);
    if (result == SettlementResult::Unresolved)
    {
        player.RequireWalletRecovery();
        player.GetSession()->KickPlayer("Wallet mail claim requires database readback");
    }
    if (result != SettlementResult::Committed)
        return MailClaimResult::Rejected;
    mail.money = 0;
    mail.state = MAIL_STATE_CHANGED;
    player.m_mailsUpdated = true;
    NotifyWalletChanged(*player.GetSession());
    return MailClaimResult::Committed;
}
}

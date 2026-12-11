#include "AscensionFreePick.h"
#include "Area52WalletRuntime.h"
#include "Area52WalletNativeCurrency.h"
#include "Area52WalletPending.h"
#include "Area52WalletSnapshot.h"
#include "Chat.h"
#include "DatabaseEnv.h"
#include "Player.h"
#include "QueryResult.h"
#include "WorldPacket.h"
#include "WorldSession.h"

namespace Area52::Wallet
{
bool CanPublishSnapshot(Player const& player)
{
    return RuntimeReady() && RuntimeEnabled() &&
        player.GetAccountWalletState() && !player.RequiresWalletRecovery() &&
        AscensionFreePick::Applies(&player) && !player.GetSession()->IsBot();
}

void PublishWalletUnavailable(WorldSession& session)
{
    if (auto* player = session.GetPlayer())
    {
        WorldPacket packet;
        ChatHandler::BuildChatPacket(packet, CHAT_MSG_WHISPER, LANG_ADDON, player, player,
            "A52WALLET\tDISABLED");
        session.SendPacket(&packet);
    }
}

void NotifyWalletChanged(WorldSession& session)
{
    if (auto* player = session.GetPlayer())
    {
        if (!RefreshGoldProjection(*player) || !RefreshNativeCurrencies(*player))
        {
            player->RequireWalletRecovery();
            session.KickPlayer("Wallet display requires authoritative reload");
            return;
        }
        WorldPacket packet;
        ChatHandler::BuildChatPacket(packet, CHAT_MSG_WHISPER, LANG_ADDON, player, player,
            "A52WALLET\tDIRTY");
        session.SendPacket(&packet);
    }
}

void PublishSnapshot(WorldSession& session, std::uint32_t realm, std::string token)
{
    auto* player = session.GetPlayer();
    if (!realm || !session.GetAccountId() || !player || !ValidSnapshotToken(token))
        return;
    if (!CanPublishSnapshot(*player))
    {
        PublishWalletUnavailable(session);
        return;
    }
    auto guid = player->GetGUID();
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_WALLET_MIGRATION);
    statement->SetData(0, realm);
    statement->SetData(1, session.GetAccountId());
    session.GetQueryProcessor().AddCallback(CharacterDatabase.AsyncQuery(statement).WithPreparedCallback(
        [&session, realm, token, guid](PreparedQueryResult result)
        {
            if (!result || !result->Fetch()[0].Get<std::uint64_t>() || !session.GetPlayer() ||
                session.GetPlayer()->GetGUID() != guid)
                return;
            if (!CanPublishSnapshot(*session.GetPlayer()))
            {
                PublishWalletUnavailable(session);
                return;
            }
            LoadBalances(session, realm, [&session, token, guid](std::optional<BalanceSnapshot> balances)
            {
                auto* player = session.GetPlayer();
                if (!balances || !player || player->GetGUID() != guid)
                    return;
                if (!CanPublishSnapshot(*player))
                {
                    PublishWalletUnavailable(session);
                    return;
                }
                for (std::uint32_t currency : {0U, 975001U, 375250U, 97751U, 1297306U})
                    balances->try_emplace(currency, Balance{0, 0});
                std::map<std::uint32_t, Amount> characterBalances;
                for (std::uint32_t currency : {383080U, 383081U})
                    characterBalances.emplace(currency, player->GetItemCount(currency, true));
                std::vector<std::string> messages;
                if (!SnapshotMessages(token, *balances, characterBalances, messages))
                    return;
                for (auto const& message : messages)
                {
                    WorldPacket packet;
                    ChatHandler::BuildChatPacket(packet, CHAT_MSG_WHISPER, LANG_ADDON, player, player,
                        "A52WALLET\t" + message);
                    session.SendPacket(&packet);
                }
            });
        }));
}
}

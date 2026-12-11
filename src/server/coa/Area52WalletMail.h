#ifndef AREA52_WALLET_MAIL_H
#define AREA52_WALLET_MAIL_H

class Player;
struct Mail;

namespace Area52::Wallet
{
enum class MailClaimResult { Legacy, Committed, Rejected };
MailClaimResult ClaimMailMoney(Player& player, Mail& mail);
}

#endif

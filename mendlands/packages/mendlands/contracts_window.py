"""The window of the contracts: those which are signed, with what is still to be given, then what the villages ask for."""
import textwrap

from .contracts import DEALS, SIGNED
from .toolbar import EDGE, GOOD, PALE, PLATE, SHORT, TEXT
from .window import MARGIN, WIDE, Window

ROW, PICTURE = 92., 60.
PICTURES = {"seeds": "gather"}       # of what has another name on the buttons


class ContractsWindow(Window):
    title, key = "contracts", "8"

    def fill(self, tr, game, contracts):
        y = self.heading(tr("contracts_signed", len(contracts.signed), SIGNED), 58)
        for name in contracts.signed:
            self.deal(tr, contracts, name, y, True)
            y += ROW
        if not contracts.signed:
            self.text(tr("contracts_none"), MARGIN - 8, y + 12, PALE, .82)
            y += 34
        refused = contracts.refusal()
        y = self.heading(tr("contracts_offers"), y + 6, tr(refused) if refused else "")
        offers = contracts.offers
        for name in offers:
            if self.deal(tr, contracts, name, y, False, refused):
                contracts.sign(name)
            y += ROW
        if not offers:
            self.text(tr("contracts_sulk", contracts.trusted - contracts.day) if contracts.day < contracts.trusted else tr("contracts_later"), MARGIN - 8, y + 12, SHORT, .82)
            y += 34
        for line in textwrap.wrap(tr("contracts_help"), 70):
            self.text(line, MARGIN - 8, y + 18, PALE, .76)
            y += 19

    def deal(self, tr, contracts, name, y, signed, refused=None):
        """A contract. True when its button is clicked."""
        deal = DEALS[name]
        self.box(MARGIN - 6, y, WIDE - 2 * MARGIN + 12, ROW - 6, PLATE)
        self.picture(PICTURES.get(deal.asks, deal.asks), MARGIN, y + 12, PICTURE)
        x = MARGIN + PICTURE + 8
        self.text(tr("deal_" + name), x, y + 15, EDGE, .92)
        self.text(tr("asks_" + (deal.asks if deal.asks in ("lake", "seeds", "kit") else "goods"), deal.amount, tr(deal.asks) if deal.asks != "lake" else ""), x, y + 36, TEXT, .82)
        self.text(tr("contract_gives", deal.credits, tr("gift_" + (deal.gives if deal.gives in ("seeds", "kit", "energy") else "goods"), deal.gift, tr(deal.gives) if deal.gives != "seeds" else "")), x, y + 55, GOOD, .78)
        if not signed:
            self.text(tr("contract_days", deal.days), x, y + 73, PALE, .74)
            return not refused and self.words(tr("contract_sign"), WIDE - 118, y + 50)
        done, last = contracts.done(name), contracts.signed[name][1]
        self.box(x, y + 69, 300, 8, "#11171A")
        self.box(x, y + 69, 300 * done / deal.amount, 8, GOOD)
        self.text(f"{done} / {deal.amount}", x + 312, y + 73, TEXT, .76)
        self.text(tr("contract_left", max(0, last - contracts.day)), WIDE - MARGIN, y + 15, SHORT if last - contracts.day < 2 else PALE, .76, "left")
        return False

"""
Portfolio Manager Module

Gestisce lo stato del portafoglio, caricamento/salvataggio JSON e operazioni contabili.
Isola la logica di stato per facilitare il testing senza dipendenze da file system.
"""

import json
import shutil
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Union


@dataclass
class Holding:
    """Rappresenta una posizione nel portafoglio."""
    ticker: str
    units: float
    total_cost: float  # Totale investito in EUR
    
    @property
    def avg_price(self) -> float:
        if self.units == 0: return 0.0
        return self.total_cost / self.units


@dataclass
class Transaction:
    """Rappresenta una transazione (storico)."""
    date: str
    type: str  # BUY, SELL, REBALANCE
    ticker: str
    units: float
    price: float
    total: float
    note: str = ""


class PortfolioManager:
    """
    Gestisce lo stato del portafoglio.
    Wrappa il dizionario di stato raw per fornire metodi tipizzati.
    """
    
    def __init__(self, state_file: Optional[Path] = None):
        self.state_file = state_file
        self._state = self._get_empty_state()
        
        if state_file and state_file.exists():
            self.load()
    
    def _get_empty_state(self) -> Dict:
        """Restituisce uno stato vuoto inizializzato."""
        return {
            "tickers": {},
            "equity_units": {},
            "equity_cost_basis": {},
            "gold_units": 0,
            "gold_cost_basis": 0,
            "total_invested": 0,
            "total_cash_out": 0,
            "total_realized_gains": 0,
            "gold_sold_cycle": False,
            "total_taxes_paid": 0,
            "history": [],
            "last_update": None,
            "last_review_month": None,
            "yc_leverage_entry": {'entered': False}
        }

    def load(self):
        """Carica lo stato dal file JSON."""
        if not self.state_file or not self.state_file.exists():
            return
        
        try:
            with open(self.state_file, 'r') as f:
                loaded = json.load(f)
                # Merge con defaults per sicurezza
                empty = self._get_empty_state()
                for k, v in empty.items():
                    if k not in loaded:
                        loaded[k] = v
                self._state = loaded
        except (json.JSONDecodeError, IOError) as e:
            print(f"⚠️ Errore caricamento portfolio: {e}")

    def reset(self):
        """Reset allo stato vuoto e salva."""
        self._state = self._get_empty_state()
        self.save()

    def save(self):
        """Salva lo stato su file JSON con backup automatico."""
        if not self.state_file:
            return

        # Backup prima di scrivere
        if self.state_file.exists():
            shutil.copy2(self.state_file, str(self.state_file) + ".bak")

        # Aggiorna last_update prima di salvare
        self._state["last_update"] = datetime.now().isoformat()

        with open(self.state_file, 'w') as f:
            json.dump(self._state, f, indent=2, default=str)

    # === GETTERS ===

    def get_tickers(self) -> List[str]:
        """Restituisce lista dei ticker azionari."""
        return list(self._state.get("tickers", {}).keys())

    def get_tickers_dict(self) -> Dict:
        """Restituisce dizionario ticker con metadata."""
        return self._state.get("tickers", {})
    
    def set_ticker_metadata(self, ticker: str, metadata: Dict):
        """Imposta metadata per un ticker."""
        if "tickers" not in self._state:
            self._state["tickers"] = {}
        self._state["tickers"][ticker] = metadata

    def remove_ticker(self, ticker: str):
        """Rimuove un ticker dal portafoglio (metadata e chiavi)."""
        if "tickers" in self._state and ticker in self._state["tickers"]:
            del self._state["tickers"][ticker]
        # Pulizia opzionale di altri dict se necessario
    
    def get_holding(self, ticker: str) -> Holding:
        """Restituisce info su una posizione specifica."""
        units = self._state["equity_units"].get(ticker, 0)
        total_cost = self._state["equity_cost_basis"].get(ticker, 0)
        return Holding(ticker, units, total_cost)

    def get_all_holdings(self) -> Dict[str, Holding]:
        """Restituisce tutti gli holding con units > 0."""
        return {
            ticker: self.get_holding(ticker)
            for ticker, units in self._state.get("equity_units", {}).items()
            if units > 0
        }

    def get_last_update(self) -> Optional[str]:
        """Restituisce timestamp ultimo aggiornamento."""
        return self._state.get("last_update")

    def get_gold_holding(self) -> Holding:
        """Restituisce info sulla posizione oro."""
        return Holding(
            "GOLD", 
            self._state.get("gold_units", 0), 
            self._state.get("gold_cost_basis", 0)
        )

    def get_cash_invested(self) -> float:
        """Restituisce il totale investito."""
        return self._state.get("total_invested", 0)

    @property
    def total_cash_out(self) -> float:
        return self._state.get("total_cash_out", 0)

    @property
    def total_realized_gains(self) -> float:
        return self._state.get("total_realized_gains", 0)

    @property
    def net_cost_basis(self) -> float:
        """Somma equity_cost_basis + gold_cost_basis (posizioni attive)."""
        equity_cb = sum(self._state.get("equity_cost_basis", {}).values())
        gold_cb = self._state.get("gold_cost_basis", 0)
        return equity_cb + gold_cb

    # === STATE PROPERTIES ===

    @property
    def gold_sold_cycle(self) -> bool:
        return self._state.get("gold_sold_cycle", False)

    @gold_sold_cycle.setter
    def gold_sold_cycle(self, value: bool):
        self._state["gold_sold_cycle"] = value

    @property
    def total_taxes_paid(self) -> float:
        return self._state.get("total_taxes_paid", 0)

    @property
    def last_review_month(self) -> Optional[str]:
        return self._state.get("last_review_month")

    @last_review_month.setter
    def last_review_month(self, value: str):
        self._state["last_review_month"] = value

    @property
    def yc_leverage_entry(self) -> Dict:
        return self._state.get("yc_leverage_entry", {'entered': False})
        
    @yc_leverage_entry.setter
    def yc_leverage_entry(self, value: Dict):
        self._state["yc_leverage_entry"] = value

    def record_tax_payment(self, amount: float):
        """Registra pagamento tasse."""
        current = self._state.get("total_taxes_paid", 0)
        self._state["total_taxes_paid"] = current + amount

    # === ACTIONS ===

    def add_equity_transaction(
        self,
        ticker: str,
        units: float,
        price: float,
        tx_type: str = "BUY",
        fee: float = 0,
        note: str = "",
        gain_eur: Optional[float] = None,
        taxes_paid: Optional[float] = None,
    ):
        """Registra una transazione azionaria e aggiorna lo stato."""
        if ticker not in self._state["equity_units"]:
            self._state["equity_units"][ticker] = 0
            self._state["equity_cost_basis"][ticker] = 0

        current_units = self._state["equity_units"][ticker]
        current_cost_total = self._state["equity_cost_basis"][ticker]

        if tx_type == "BUY":
            tx_cost = units * price

            self._state["equity_units"][ticker] = current_units + units
            self._state["equity_cost_basis"][ticker] = current_cost_total + tx_cost
            self._state["total_invested"] += tx_cost

        elif tx_type == "SELL":
            new_units = current_units - units
            if new_units < -0.001:
                raise ValueError(f"Vendita {units} > Possedute {current_units}")
            new_units = max(0, new_units)  # Evita -0.0 da float

            # FIFO/Proportional logic: reduce cost basis proportionally
            cost_of_sold = 0
            if current_units > 0:
                cost_of_sold = (current_cost_total / current_units) * units

            self._state["equity_units"][ticker] = new_units
            self._state["equity_cost_basis"][ticker] = current_cost_total - cost_of_sold
            # total_invested NON viene decrementato: rappresenta "cash iniettato dall'utente"

            # Aggiorna total_cash_out
            sell_proceeds = units * price
            self._state["total_cash_out"] = self._state.get("total_cash_out", 0) + sell_proceeds

            # Aggiorna realized gains e taxes
            if gain_eur is not None and gain_eur > 0:
                self._state["total_realized_gains"] = self._state.get("total_realized_gains", 0) + gain_eur
            if taxes_paid is not None and taxes_paid > 0:
                self.record_tax_payment(taxes_paid)

            # Cleanup se units arriva a 0
            if new_units == 0:
                del self._state["equity_units"][ticker]
                del self._state["equity_cost_basis"][ticker]
                self.remove_ticker(ticker)

        # Aggiungi a history
        self._record_transaction(tx_type, ticker, units, price, fee=fee, note=note,
                                 gain_eur=gain_eur, taxes_paid=taxes_paid)
        self.save()

    def add_gold_transaction(
        self,
        units: float,
        price: float,
        tx_type: str = "BUY",
        fee: float = 0,
        note: str = "",
        gain_eur: Optional[float] = None,
        taxes_paid: Optional[float] = None,
    ):
        """Registra transazione oro."""
        current_units = self._state.get("gold_units", 0)
        current_cost_total = self._state.get("gold_cost_basis", 0)

        if tx_type == "BUY":
            tx_cost = units * price
            self._state["gold_units"] = current_units + units
            self._state["gold_cost_basis"] = current_cost_total + tx_cost
            self._state["total_invested"] += tx_cost

        elif tx_type == "SELL":
            if units > current_units + 0.001:
                raise ValueError(f"Vendita {units} > Possedute {current_units}")

            cost_of_sold = 0
            if current_units > 0:
                cost_of_sold = (current_cost_total / current_units) * units

            self._state["gold_units"] = max(0, current_units - units)
            self._state["gold_cost_basis"] = max(0, current_cost_total - cost_of_sold)
            # total_invested NON viene decrementato: stessa semantica di equity SELL

            # Aggiorna total_cash_out
            sell_proceeds = units * price
            self._state["total_cash_out"] = self._state.get("total_cash_out", 0) + sell_proceeds

            # Aggiorna realized gains e taxes
            if gain_eur is not None and gain_eur > 0:
                self._state["total_realized_gains"] = self._state.get("total_realized_gains", 0) + gain_eur
            if taxes_paid is not None and taxes_paid > 0:
                self.record_tax_payment(taxes_paid)

        self._record_transaction(tx_type, "GOLD", units, price, fee=fee, note=note,
                                 gain_eur=gain_eur, taxes_paid=taxes_paid)
        self.save()

    def _record_transaction(
        self,
        action: str,
        ticker: str,
        units: float,
        price: float,
        fee: float = 0,
        note: str = "",
        gain_eur: Optional[float] = None,
        taxes_paid: Optional[float] = None,
    ):
        """Aggiunge record alla history. Usa 'action' come chiave (coerente con JSON)."""
        record = {
            "date": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "action": action,
            "ticker": ticker,
            "units": float(units),
            "price_eur": float(price),
            "amount": round(float(units * price), 2),
        }
        if fee:
            record["fee"] = float(fee)
        if note:
            record["note"] = note
        if gain_eur is not None:
            record["gain_eur"] = float(gain_eur)
        if taxes_paid is not None and taxes_paid > 0:
            record["taxes_paid"] = float(taxes_paid)
        self._state["history"].append(record)

    def record_event(self, event_type: str, details: Dict):
        """
        Registra un evento custom nella history.

        Args:
            event_type: Tipo evento (es. "ROTATION", "LEVERAGE_ENTRY", "REVIEW")
            details: Dizionario con dettagli dell'evento
        """
        record = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": event_type,
            **details
        }
        self._state["history"].append(record)
        self.save()

    def get_history(self) -> List[Dict]:
        """Restituisce lo storico delle transazioni."""
        return self._state.get("history", [])

    # === EXECUTE OPERATIONS ===

    # === VALIDATION & RECALCULATION ===

    def recalculate_totals(self) -> Dict[str, float]:
        """Ricostruisce total_invested, total_cash_out, total_realized_gains dalla history."""
        total_invested = 0.0
        total_cash_out = 0.0
        total_realized_gains = 0.0
        total_taxes_paid = 0.0

        for entry in self._state.get("history", []):
            action = entry.get("action", entry.get("type", ""))
            amount = entry.get("amount", entry.get("total", 0))

            if action == "BUY":
                total_invested += amount
            elif action == "SELL":
                total_cash_out += amount
                gain = entry.get("gain_eur", 0)
                if gain and gain > 0:
                    total_realized_gains += gain
                tax = entry.get("taxes_paid", 0)
                if tax and tax > 0:
                    total_taxes_paid += tax

        self._state["total_invested"] = round(total_invested, 2)
        self._state["total_cash_out"] = round(total_cash_out, 2)
        self._state["total_realized_gains"] = round(total_realized_gains, 2)
        self._state["total_taxes_paid"] = round(total_taxes_paid, 2)

        return {
            "total_invested": self._state["total_invested"],
            "total_cash_out": self._state["total_cash_out"],
            "total_realized_gains": self._state["total_realized_gains"],
            "total_taxes_paid": self._state["total_taxes_paid"],
        }

    def validate(self) -> List[str]:
        """Verifica coerenza JSON. Ritorna lista di errori (vuota = OK)."""
        errors = []

        # Units >= 0
        for ticker, units in self._state.get("equity_units", {}).items():
            if units < 0:
                errors.append(f"units negative: {ticker} = {units}")

        if self._state.get("gold_units", 0) < 0:
            errors.append(f"gold_units negative: {self._state['gold_units']}")

        # Orphan cost_basis (cost_basis senza ticker in equity_units)
        eq_units_keys = set(self._state.get("equity_units", {}).keys())
        eq_cb_keys = set(self._state.get("equity_cost_basis", {}).keys())
        orphans = eq_cb_keys - eq_units_keys
        for t in orphans:
            errors.append(f"orphan cost_basis: {t} ha cost_basis ma non equity_units")

        # Orphan equity_units (units senza cost_basis)
        missing_cb = eq_units_keys - eq_cb_keys
        for t in missing_cb:
            errors.append(f"missing cost_basis: {t} ha equity_units ma non cost_basis")

        # Tickers dict vs equity_units
        ticker_keys = set(self._state.get("tickers", {}).keys())
        active_eq = {t for t, u in self._state.get("equity_units", {}).items() if u > 0}
        missing_meta = active_eq - ticker_keys
        for t in missing_meta:
            errors.append(f"missing metadata: {t} ha units>0 ma non è in tickers")

        # total_invested >= 0
        if self._state.get("total_invested", 0) < 0:
            errors.append(f"total_invested negativo: {self._state['total_invested']}")

        return errors

    # === EXECUTE OPERATIONS ===

    def execute_purchase(
        self,
        monthly_investment: float,
        gold_alloc: float,
        eq_weights: Dict[str, float],
        gold_etc_price: float,
        equity_prices: Dict[str, float],
        strategy_name: str = "Strategy+Layers",
    ) -> Dict:
        """
        Execute monthly purchase.

        Args:
            monthly_investment: Amount to invest
            gold_alloc: Gold allocation (0-1)
            eq_weights: Equity weights dict (normalized to 1.0)
            gold_etc_price: Gold ETC price (EUR)
            equity_prices: Dict of equity prices (EUR)
            strategy_name: Strategy name for logging

        Returns:
            Dict with purchase details
        """
        tickers = self.get_tickers()
        equity_alloc = 1 - gold_alloc

        # Calculate amounts
        gold_amount = monthly_investment * gold_alloc
        equity_amount = monthly_investment * equity_alloc

        # Buy gold
        if gold_amount > 0:
            gold_units = gold_amount / gold_etc_price
            self.add_gold_transaction(gold_units, gold_etc_price, "BUY")

        # Buy equity
        for ticker in tickers:
            weight = eq_weights.get(ticker, 0)
            amount = equity_amount * weight
            if amount > 0 and ticker in equity_prices:
                units = amount / equity_prices[ticker]
                self.add_equity_transaction(ticker, units, equity_prices[ticker], "BUY")

        # Record event
        self.record_event('MONTHLY_BUY', {
            "amount": monthly_investment,
            "gold_alloc": gold_alloc,
            "strategy": strategy_name,
            "weights": eq_weights,
        })

        return {
            "gold_amount": gold_amount,
            "equity_amount": equity_amount,
            "gold_alloc": gold_alloc,
            "eq_weights": eq_weights,
        }

    def execute_rotation(
        self,
        old_ticker: str,
        new_ticker: str,
        old_price: float,
        new_price: float,
        new_ticker_metadata: Dict,
        eur_usd_rate: float,
        tax_rate: float = 0.26,
        leader_ticker: Optional[str] = None,
        leader_price: Optional[float] = None,
        leader_split: float = 0.30,
        new_split: float = 0.70,
    ) -> Optional[Dict]:
        """
        Execute rotation SPLIT 30/70: sell old_ticker and distribute proceeds.

        All prices are expected in EUR (caller converts with price_to_eur()).

        Args:
            old_ticker: Ticker to sell
            new_ticker: Ticker to buy (70%)
            old_price: Old ticker price (EUR)
            new_price: New ticker price (EUR)
            new_ticker_metadata: Metadata for new ticker
            eur_usd_rate: EUR/USD exchange rate (for logging only)
            tax_rate: Tax rate (default 26%)
            leader_ticker: Optional leader ticker for 30%
            leader_price: Leader ticker price (EUR)
            leader_split: Fraction for leader (default 0.30)
            new_split: Fraction for new (default 0.70)

        Returns:
            Dict with rotation details or None if failed
        """
        import copy

        # Verify old_ticker is in portfolio
        h_old = self.get_holding(old_ticker)
        old_units = h_old.units
        if old_units <= 0:
            return None

        # Verify new_ticker is not already in portfolio
        tickers = self.get_tickers()
        if new_ticker in tickers and new_ticker != old_ticker:
            return None

        # Sanity check: prezzi devono essere in EUR (caller usa price_to_eur())
        # Un prezzo USD non convertito sarebbe ~8% più alto del valore EUR
        if old_price <= 0 or new_price <= 0:
            raise ValueError(f"Prezzi devono essere positivi: old={old_price}, new={new_price}")

        # Calculate values in EUR (prices already in EUR)
        old_value_eur = old_units * old_price

        # Cost basis (tracked in EUR)
        cost_basis_eur = h_old.total_cost

        # Gain in EUR (for Italian taxes)
        gain_eur = old_value_eur - cost_basis_eur
        tax_eur = gain_eur * tax_rate if gain_eur > 0 else 0
        net_proceeds_eur = old_value_eur - tax_eur

        # Backup state for rollback
        state_backup = copy.deepcopy(self._state)

        # Rotation is internal rebalancing, not new cash injection
        original_total_invested = self._state["total_invested"]

        try:
            # Remove old ticker
            self.remove_ticker(old_ticker)

            # Add new ticker
            self.set_ticker_metadata(new_ticker, new_ticker_metadata)

            # Remove old ticker from holdings
            if old_ticker in self._state["equity_units"]:
                del self._state["equity_units"][old_ticker]
            if "equity_cost_basis" in self._state and old_ticker in self._state["equity_cost_basis"]:
                del self._state["equity_cost_basis"][old_ticker]

            # Execute purchases in EUR
            if leader_ticker and leader_price:
                # Split 30/70
                leader_amount_eur = net_proceeds_eur * leader_split
                new_amount_eur = net_proceeds_eur * new_split

                leader_units = leader_amount_eur / leader_price
                new_units = new_amount_eur / new_price

                self.add_equity_transaction(new_ticker, new_units, new_price, "BUY")
                self.add_equity_transaction(leader_ticker, leader_units, leader_price, "BUY")
            else:
                # 100% to new
                new_units = net_proceeds_eur / new_price
                self.add_equity_transaction(new_ticker, new_units, new_price, "BUY")

            # Record taxes
            if tax_eur > 0:
                self.record_tax_payment(tax_eur)

            # Record event
            rotation_details = {
                "strategy": "SPLIT_30_70" if leader_ticker else "ALL_IN",
                "old_ticker": old_ticker,
                "old_units": float(old_units),
                "old_price_eur": float(old_price),
                "old_value_eur": float(old_value_eur),
                "new_ticker": new_ticker,
                "new_units": float(new_units) if not leader_ticker else float(new_amount_eur / new_price),
                "new_price_eur": float(new_price),
                "eur_usd_rate": float(eur_usd_rate),
                "cost_basis_eur": float(cost_basis_eur),
                "gain_eur": float(gain_eur),
                "taxes_paid_eur": float(tax_eur),
                "net_proceeds_eur": float(net_proceeds_eur),
            }

            if leader_ticker:
                rotation_details["leader_ticker"] = leader_ticker
                rotation_details["leader_units_added"] = float(leader_units)
                rotation_details["leader_amount_eur"] = float(net_proceeds_eur * leader_split)
                rotation_details["new_amount_eur"] = float(net_proceeds_eur * new_split)

            self.record_event("ROTATION", rotation_details)

            # Restore: no new cash was injected
            self._state["total_invested"] = original_total_invested

            return rotation_details

        except Exception as e:
            # Rollback
            self._state = state_backup
            self.save()
            raise e

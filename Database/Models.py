from peewee import *
from .BaseModel import BaseModel
from datetime import timedelta
import pandas as pd
import numpy as np


class SymbolModel(BaseModel):
    symbol = CharField()
    description = CharField()
    nation = CharField()
    data_source = CharField()
    strike_increments = DecimalField(null=True, decimal_places=2)


class EquityModel(BaseModel):
    symbol = ForeignKeyField(SymbolModel, backref='equity')
    date = DateTimeField()
    open = DecimalField(decimal_places=2)
    high = DecimalField(decimal_places=2)
    low = DecimalField(decimal_places=2)
    close = DecimalField(decimal_places=2)
    adjusted_close = DecimalField(decimal_places=4)
    volume = IntegerField()
    dividend_amount = DecimalField(decimal_places=2)
    split_coefficient = DecimalField()

    @staticmethod
    def set_dataframe_dtypes(dataframe):
        dataframe['open'] = pd.to_numeric(dataframe['open'])
        dataframe['high'] = pd.to_numeric(dataframe['high'])
        dataframe['low'] = pd.to_numeric(dataframe['low'])
        dataframe['close'] = pd.to_numeric(dataframe['close'])
        dataframe['adjusted_close'] = pd.to_numeric(dataframe['adjusted_close'])
        dataframe['volume'] = pd.to_numeric(dataframe['volume'])
        dataframe['dividend_amount'] = pd.to_numeric(dataframe['dividend_amount'])
        dataframe['split_coefficient'] = pd.to_numeric(dataframe['split_coefficient'])
        dataframe['date'] = pd.to_datetime(dataframe['date'])

        dataframe = dataframe.set_index('date')
        return dataframe

    @classmethod
    def to_dataframe(cls, data):
        dataframe = pd.DataFrame(list(data.dicts()))
        dataframe = cls.set_dataframe_dtypes(dataframe)
        return dataframe

    @classmethod
    def from_dataframe_row(cls, row, symbol, date=None):
        # 'Date' is used as in index, therefore is not part of row. We assume it's part of the row if it's
        # not provided separately.
        result = cls()
        if date is None:
            result.date = row['date']
        else:
            result.date = date

        result.symbol = symbol
        result.open = row['1. open']
        result.high = row['2. high']
        result.low = row['3. low']
        result.close = row['4. close']
        result.adjusted_close = row['5. adjusted close']
        result.volume = row['6. volume']
        result.dividend_amount = row['7. dividend amount']
        result.split_coefficient = row['8. split coefficient']

        return result


class OptionModel(BaseModel):
    symbol = ForeignKeyField(SymbolModel, backref='options')
    data_date = DateTimeField()
    ask_price = DecimalField(decimal_places=2, null=True)
    ask_size = IntegerField(null=True)
    bid_price = DecimalField(decimal_places=2, null=True)
    bid_size = IntegerField(null=True)
    delta = DecimalField(decimal_places=4, null=True)
    expiration_date = DateTimeField()
    gamma = DecimalField(decimal_places=4, null=True)
    implied_volatility = DecimalField(decimal_places=4, null=True)
    last_price = DecimalField(decimal_places=2, null=True)
    open_interest = IntegerField(null=True)
    type = CharField()
    rho = IntegerField(null=True)
    strike_price = DecimalField(decimal_places=2)
    underlying_price = DecimalField(decimal_places=2, null=True)
    vega = DecimalField(decimal_places=4, null=True)
    volume = IntegerField(null=True)

    class Meta:
        indexes = (
            (('symbol_id', 'data_date', 'expiration_date', 'strike_price', 'type'), True),
        )

    @classmethod
    def get_available_expiries(cls, symbol_model, data_date, min_days=None, max_days=None):
        result = cls().select(OptionModel.expiration_date).distinct().where(
            (OptionModel.symbol == symbol_model) & (OptionModel.data_date == data_date))
        if min_days is not None:
            min_expiration = data_date + timedelta(days=min_days)
            result = result.where(OptionModel.expiration_date >= min_expiration)
        if max_days is not None:
            max_expiration = data_date + timedelta(days=max_days)
            result = result.where(OptionModel.expiration_date <= max_expiration)

        return result

    @classmethod
    def get_historic_options_chain(cls, symbol_model, data_date, expiration_date):
        return cls().select().where(
            (OptionModel.symbol == symbol_model) & (OptionModel.data_date == data_date) &
            (OptionModel.expiration_date == expiration_date))

    @classmethod
    def get_option_at_date(cls, option, date):
        result = cls().select().where(
            (OptionModel.symbol == option.symbol) &
            (OptionModel.data_date == date) &
            (OptionModel.expiration_date == option.expiration_date) &
            (OptionModel.type == option.type) &
            (OptionModel.strike_price == option.strike_price)
        )

        return result

    @classmethod
    def get_underlying_price_history(cls, symbol_db, start_date=None, end_date=None):
        result = OptionModel.select(OptionModel.data_date, OptionModel.underlying_price).distinct().where(
            OptionModel.symbol == symbol_db)
        if start_date is not None:
            result = result.where(OptionModel.data_date >= start_date)
        if end_date is not None:
            result = result.where(OptionModel.data_date <= end_date)
        return result

    @classmethod
    def from_tradier_dataframe_row(cls, row, symbol, strike_price, expiration_date, option_type, date=None):
        # 'Date' might be used as in index, therefore is not part of row. We assume it's part of the row if it's
        # not provided separately.
        result = cls()
        if date is None:
            result.data_date = row['date']
        else:
            result.data_date = date

        result.symbol = symbol
        result.strike_price = strike_price
        result.expiration_date = expiration_date
        result.type = option_type
        result.volume = row['volume']
        if not np.isnan(row['close']):
            result.last_price = row['close']
        else:
            result.last_price = row['open']

        return result


class EarningsReleaseModel(BaseModel):
    symbol = ForeignKeyField(SymbolModel, backref='earningsrelease')
    date = DateTimeField()
    type = CharField()

    class Meta:
        indexes = (
            (('symbol_id', 'date'), True),
        )

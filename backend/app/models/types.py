from .. import db

# BIGINT in MySQL, plain INTEGER in SQLite (SQLite only auto-increments INTEGER PKs)
BigInt = db.BigInteger().with_variant(db.Integer, 'sqlite')
SmallInt = db.SmallInteger().with_variant(db.Integer, 'sqlite')

import s_taper
from s_taper.consts import *

user_scheme = {
    'name': TEXT,
    'famil': TEXT
}
user = s_taper.Taper('danni', 'dannie.db').create_table(user_scheme)

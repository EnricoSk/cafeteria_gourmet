from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, DecimalField, IntegerField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, NumberRange

class RegisterForm(FlaskForm):
    nome = StringField("Nome", validators=[DataRequired(), Length(min=2, max=150)])
    email = StringField("E-mail", validators=[DataRequired(), Email()])
    senha = PasswordField("Senha", validators=[DataRequired(), Length(min=6)])

class LoginForm(FlaskForm):
    email = StringField("E-mail", validators=[DataRequired(), Email()])
    senha = PasswordField("Senha", validators=[DataRequired()])

class ProductForm(FlaskForm):
    nome = StringField("Nome", validators=[DataRequired()])
    descricao = TextAreaField("Descrição")
    preco = DecimalField("Preço", validators=[DataRequired(), NumberRange(min=0)])
    estoque = IntegerField("Estoque", validators=[DataRequired(), NumberRange(min=0)])
    categoria = StringField("Categoria")

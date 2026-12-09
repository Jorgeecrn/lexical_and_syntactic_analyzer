# coding: utf-8

from Lexer import CoolLexer
from sly import Parser
import sys
import os
from Clases import *


class CoolParser(Parser):
    nombre_fichero = ''
    tokens = CoolLexer.tokens
    debugfile = "salida.out"
    errores = []

    #el programa es una lista de clases 
    @_('lista_clases')
    def programa(self, p):
        return Programa(secuencia=p.lista_clases)

    #al crear la lista de clases, se devuelve una lista con todas las clases que se han ido creando
    @_('clase ";"')
    def lista_clases(self, p):
        return [p.clase]

    #definimos la clase con todo lo que usará, caracteristicas está en vacio asi que no esta definido
    @_('CLASS TYPEID "{" "}"')
    def clase(self, p):
        return Clase(nombre=p.TYPEID,
                     padre='Object',
                     nombre_fichero=self.nombre_fichero,
                     caracteristicas=[])

    
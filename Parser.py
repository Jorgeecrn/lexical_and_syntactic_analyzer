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

    #tabla de precedencias mencionada en la linea 141
    precedence = (
        ('right', 'IN'),
        ('right', 'ASSIGN'),
        ('right', 'NOT'),
        ('nonassoc', 'LE', '<', '='),
        ('left', '+', '-'),
        ('left', '*', '/'),
        ('right', '~'),     #negacion
        ('right', 'ISVOID'), #si algo es nulo
        ('left', '.'), # este va el ultimo, porque es el de mayor precedencia
    )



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


    # clase con cosas dentro: class Nombre { ... }, en el caso del classonfield es algo como clase(hello,onject,[atributo])
    @_('CLASS TYPEID "{" lista_caracteristicas "}"')
    def clase(self, p):
        return Clase(nombre=p.TYPEID,
                    padre='Object',
                    nombre_fichero=self.nombre_fichero,
                    caracteristicas=p.lista_caracteristicas)



    #creamos una lista de caracteristicas, no 0bstante por ahora, una sola caracteristica seguida de ';'
    @_('caracteristica ";"')
    def lista_caracteristicas(self, p):
        return [p.caracteristica]
    
    # atributo sin valor inicial: de forma  nombre : Tipo   ##en el caso del classonfield seria (foo:Int)
    @_('OBJECTID ":" TYPEID')
    def caracteristica(self, p):
        return Atributo(linea=p.lineno,
                        nombre=p.OBJECTID,
                        tipo=p.TYPEID,
                        cuerpo=NoExpr())
    #como resultado nos da 1/27 classonfield

    #aqui crearemos un atributo con valor inicial
    @_('OBJECTID ":" TYPEID ASSIGN expresion')
    def caracteristica(self, p):
        return Atributo(linea=p.lineno,
                        nombre=p.OBJECTID,
                        tipo=p.TYPEID,
                        cuerpo=p.expresion)

    #quermos pasar el classtwofiels, para ello deberemos de poner más de una clase
    @_('lista_caracteristicas caracteristica ";"')
    def lista_caracteristicas(self, p):
        return p.lista_caracteristicas + [p.caracteristica]
    #como resultado nos da 1/27 classtwofields

    #Ahora bien para resolver multiples atributos, ahora mismo Atributos, solo reconoce nombre y tipo, pero en multiple atributes ahi una f
    #crearemos, los metodos, los mismo que el atributo pero con expresion
    @_('OBJECTID "(" ")" ":" TYPEID "{" expresion "}"')
    def caracteristica(self, p):
        return Metodo(nombre=p.OBJECTID,
                    tipo=p.TYPEID,
                    cuerpo=p.expresion)

    #ahora deberemos de poner un cuerpo de expresion si son valores sueltos por ejemplo 67, "hello", true, funcion...
    @_('INT_CONST')
    def expresion(self, p):
        return Entero(valor=p.INT_CONST)
    
    @_('STR_CONST')
    def expresion(self, p):
        return String(valor=p.STR_CONST)
    
    @_('BOOL_CONST')
    def expresion(self, p):
        return Booleano(valor=p.BOOL_CONST)

    @_('OBJECTID')
    def expresion(self, p):
        return Objeto(nombre=p.OBJECTID)
    #asi resolviendo MultipleAtributtes como resultado, pasamos 3/27 tests

    #Para la asignación, la flecha <- ya esta implementada en el lexer. Resulta algo como object <- expresion, por ejemplo foo <- 67
    @_('OBJECTID ASSIGN expresion')
    def expresion(self, p):
        return Asignacion(nombre=p.OBJECTID,
                          cuerpo=p.expresion)
    #asi resolvemos assigment test dando como resultado 4/28 tests pasados

    #llamada sobre un objeto sin argumentos: foo.bar()
    @_('expresion "." OBJECTID "(" ")"')
    def expresion(self, p):
        return LlamadaMetodo(cuerpo=p.expresion, nombre_metodo=p.OBJECTID, argumentos=[])
    #5/28 
    #llamada sobre un objeto con argumentos: foo.bar(67, "hello", true)
    @_('expresion')
    def lista_argumentos(self, p):
        return [p.expresion]
    @_('lista_argumentos "," expresion')
    def lista_argumentos(self, p):
        return p.lista_argumentos + [p.expresion]
    @_('expresion "." OBJECTID "(" lista_argumentos ")"')
    def expresion(self, p):
        return LlamadaMetodo(cuerpo=p.expresion, nombre_metodo=p.OBJECTID, argumentos=p.lista_argumentos)

    #Iniciamos con las implementación de Let, se hará de forma recursiva
    @_('LET declaraciones_let')
    def expresion(self, p):
        return p.declaraciones_let
    #aqui no estamos construyendo ningun nodo, ya que esto lo crearan las reglas que vienen

    #caso base
    @_('OBJECTID ":" TYPEID IN expresion')
    def declaraciones_let(self, p):
        return Let(nombre=p.OBJECTID,
                   tipo=p.TYPEID,
                   inicializacion=NoExpr(),
                   cuerpo=p.expresion)
    #con esto sustituimos el Let x Int in x

    @_('OBJECTID ":" TYPEID ASSIGN expresion IN expresion')
    def declaraciones_let(self, p):
        return Let(nombre=p.OBJECTID,
                   tipo=p.TYPEID,
                   inicializacion=p.expresion0,  #la unica diferencia es que aqui si iniciamos con un valor
                   cuerpo=p.expresion1)

    #ahora implementaremos una solucion por sivienen mas declaraciones detras de la coma (,)
    @_('OBJECTID ":" TYPEID "," declaraciones_let')
    def declaraciones_let(self, p):
        return Let(nombre=p.OBJECTID,
                   tipo=p.TYPEID,
                   inicializacion=NoExpr(),       #inicia en vacio tambien
                   cuerpo=p.declaraciones_let)    #aqui esta la llamada recursiva mencionada antes

     #ahora los mismo quea antes, para cuando hay multiples declaraciones pero ahora si tienen valor inicial
    @_('OBJECTID ":" TYPEID ASSIGN expresion "," declaraciones_let')
    def declaraciones_let(self, p):
        return Let(nombre=p.OBJECTID,
                   tipo=p.TYPEID,
                   inicializacion=p.expresion,
                   cuerpo=p.declaraciones_let)

    #con este bloque pasamos letinitmultiplebindings y nestedlet 23/28 tests
    
    #bloques
    @_('"{" lista_expresiones "}"')
    def expresion(self, p):
        return Bloque(expresiones=p.lista_expresiones)
    @_('expresion ";"')
    def lista_expresiones(self, p):
        return [p.expresion]
    @_('lista_expresiones expresion ";"')
    def lista_expresiones(self, p):
        return p.lista_expresiones + [p.expresion]
    #7/28
    #parametro formal: a: Int
    @_('OBJECTID ":" TYPEID')
    def formal(self, p):
        return Formal(nombre_variable=p.OBJECTID,tipo=p.TYPEID)
    #lista de formales(1 elemento)
    @_('formal')
    def lista_formales(self,p):
        return [p.formal]
    #lista de formales (varios elementos)
    @_('lista_formales "," formal')
    def lista_formales(self,p):
        return p.lista_formales + [p.formal]
    #metodo con parametros formales
    @_('OBJECTID "(" lista_formales ")" ":" TYPEID "{" expresion "}"')
    def caracteristica(self,p):
        return Metodo(nombre=p.OBJECTID,
                      formales =p.lista_formales,
                      tipo=p.TYPEID,
                      cuerpo =p.expresion)
    
    
    
    
    #vamos ahora a implementar los operadores aritmeticos, los test saldran si ponemos la preferencia de aritmetica
    #la tabla de precedencias se pondra antes de definir cualquier regla vease en la linea 16

    #vamos con las operaciones aritmeticas, primero la suma y resta
    @_('expresion "+" expresion')
    def expresion(self, p):
        return Suma(izquierda=p.expresion0, derecha=p.expresion1)

    @_('expresion "-" expresion')
    def expresion(self, p):
        return Resta(izquierda=p.expresion0, derecha=p.expresion1)

    #proseguimos con la multiplicacion y division
    @_('expresion "*" expresion')
    def expresion(self, p):
        return Multiplicacion(izquierda=p.expresion0, derecha=p.expresion1)

    @_('expresion "/" expresion')
    def expresion(self, p):
        return Division(izquierda=p.expresion0, derecha=p.expresion1)

    #completamos los que se preceden por la izquierda
 #ahora vamos con los que se preceden por la derecha, primero la asignacion

    @_('expresion "<" expresion')
    def expresion(self, p):
        return Menor(izquierda=p.expresion0, derecha=p.expresion1)

    #ahora con menor o igual "LE"
    @_('expresion LE expresion')
    def expresion(self, p):
        return LeIgual(izquierda=p.expresion0, derecha=p.expresion1)

    #ahora con el es igual
    @_('expresion "=" expresion')
    def expresion(self, p):
        return Igual(izquierda=p.expresion0, derecha=p.expresion1)

    #y por ultimo los parentesis para agrupar
    @_('"(" expresion ")"')
    def expresion(self, p):
        return p.expresion

    #continuamos con los condicionales, primero el if
    @_('IF expresion THEN expresion ELSE expresion FI')
    def expresion(self, p):
        return Condicional(condicion=p.expresion0, verdadero=p.expresion1, falso=p.expresion2)
    #completamos ifnested test

    #ahora con el bucle while
    @_('WHILE expresion LOOP expresion POOL')
    def expresion(self, p):
        return Bucle(condicion=p.expresion0, cuerpo=p.expresion1)

    #vamos con la negacion ~ para ello deberemos añadir una linea a la tabla de precedencias, vease linea 16
    @_('"~" expresion')
    def expresion(self, p):
        return Neg(expr=p.expresion)
    #20/28
    #otra forma de escribir el not seria la siguiente
    @_('NOT expresion')                   
    def expresion(self, p):
        return Not(expr=p.expresion)

    #creamos void y la funcion new para ayudarnos a pasar el test ifnested
    #ademas de añadir la linea a la tabla de precedencias, vease linea 16
    @_('ISVOID expresion')
    def expresion(self, p):
        return EsNulo(expr=p.expresion)

    

    #new crea un objeto de esa clase, en python seria clase()
    @_('NEW TYPEID')
    def expresion(self, p):
        return Nueva(tipo=p.TYPEID)

    #empezaremos ahora a declararel case expresion y las ramas 
    @_('CASE expresion OF ramas ESAC')
    def expresion(self, p):
        return Swicht(expr=p.expresion, casos=p.ramas)

    #para la rama suelta utilizaremos el darrow definido en el lexer(<=>)
    @_('OBJECTID ":" TYPEID DARROW expresion ";"')
    def rama(self, p):
        return RamaCase(nombre_variable=p.OBJECTID,
                        tipo=p.TYPEID,
                        cuerpo=p.expresion)

    #para hacer los cases que tengan una o mas ramas implemntamos las demas funciones
    #una sola rama
    @_('rama')
    def ramas(self, p):
        return [p.rama]

    #varias ramas, una detras de otra
    @_('ramas rama')
    def ramas(self, p):
        return p.ramas + [p.rama] 
    # con esto pasamos el casemultiplebranch   

    #seguimos con dispatch, primero sin argumentos
    @_('expresion "@" TYPEID "." OBJECTID "(" ")"')
    def expresion(self, p):
        return LlamadaMetodoEstatico(cuerpo=p.expresion,
                                     clase=p.TYPEID,
                                     nombre_metodo=p.OBJECTID,
                                     argumentos=[])

    #ahora dispatch estatico con argumentos: e@Clase.f(1, 2)
    @_('expresion "@" TYPEID "." OBJECTID "(" lista_argumentos ")"')
    def expresion(self, p):
        return LlamadaMetodoEstatico(cuerpo=p.expresion,
                                     clase=p.TYPEID,
                                     nombre_metodo=p.OBJECTID,
                                     argumentos=p.lista_argumentos)
    # la unica diferencia es en losa rgumentos, antes era una lista vacia y es una lista que se creo al hacer e.f(1,2)
    #ahora si le damos uso al @ en la lista de precedencias de la linea 16, y pasamod 25/28 multipledispatch y dispatchstatic
    
    #pasaremos a resolver atoi.test el problema esta en { abort(); 0; } no tiene ningun objeto delante, y las dos reglas de llamada que tenia lo pedian
    #para eso crearemos llamadas sin receptor
    @_('OBJECTID "(" ")"')
    def expresion(self, p):
        return LlamadaMetodo(cuerpo=Objeto(nombre='self'),
                             nombre_metodo=p.OBJECTID,
                             argumentos=[])     #sin argumentos
    #y con multiples argumentos
    @_('OBJECTID "(" lista_argumentos ")"')
    def expresion(self, p):
        return LlamadaMetodo(cuerpo=Objeto(nombre='self'),
                             nombre_metodo=p.OBJECTID,
                             argumentos=p.lista_argumentos)
    #con esto resolvemos el problema de atoi test y pasamos 26/28 tests

    #vamos ahora a resolver complex, necesita inherits y ademas una segunda clase en el fichero
    #primero con inherits, es decir la herecncia de una clase oa otras

    #clase que hereda y esta vacia
    @_('CLASS TYPEID INHERITS TYPEID "{" "}"')
    def clase(self, p):
        return Clase(nombre=p.TYPEID0,
                     padre=p.TYPEID1,
                     nombre_fichero=self.nombre_fichero,
                     caracteristicas=[])

    #clase que que hereda class Nombre inherits Padre { ... }
    @_('CLASS TYPEID INHERITS TYPEID "{" lista_caracteristicas "}"')
    def clase(self, p):
        return Clase(nombre=p.TYPEID0,
                     padre=p.TYPEID1,
                     nombre_fichero=self.nombre_fichero,
                     caracteristicas=p.lista_caracteristicas)

    #vale y ahora vamos cuando hay varias clases por fichero, ya que actualmente solo reconoce una clase por fichero
    @_('lista_clases clase ";"')
    def lista_clases(self, p):
        return p.lista_clases + [p.clase]

    #Y por último haremos Test wrong, que permite mandar mensajes de error cuando tengamos el código mal
    #empezaremos por modificar luna funcion que teniamos antes para detectar la linea del error de codigo vease Linea 66

    #para que puedan aparecer estos errores, el programa debe ser capaz de procesar codigo mal escrito 
    #empezaremos por la caracteristica separada por la coma
    @_('caracteristica ","')
    def lista_caracteristicas(self, p):
        c = p.caracteristica
        self.errores.append(
            f'Error despues definición de {c.nombre}:{c.tipo} '
            f'en la linea {c.linea}, no sería ;?')
        self.errores_propios= True
        return [c]

    #ahora detectamos cuando hay mas de una caracteristica delante de la ,
    @_('lista_caracteristicas caracteristica ","')
    def lista_caracteristicas(self, p):
        c = p.caracteristica
        self.errores.append(
            f'Error despues definición de {c.nombre}:{c.tipo} '
            f'en la linea {c.linea}, no sería ;?')  #aqui en c.linea usamos el lineno que implementamos previamente
        self.errores_propios=True
        return p.lista_caracteristicas + [c]        #como se aprecia siempre usamos recursión

    #vamos ahora con los errores de tipo, exactamente aquellos parametros sin tipo
    #f(x) en vez de f(x : Int)
    @_('OBJECTID')
    def formal(self, p):
        self.errores_tardios.append(
            f'Error en la definición de {p.OBJECTID} '
            f'en la linea {p.lineno}, no faltaría el tipo?')
        return Formal(nombre_variable=p.OBJECTID,
                      tipo='_no_type')


    #por ultimo definiremos una sola funcion, por eso no lleva @_
    #nos servira para detectar errores previstos, de aquellos que no



    """
    def error(self, t):
        if t is None:
            self.errores.append('Error sintáctico: fin de fichero inesperado')
            return
        self.errores.append(
            f'Error sintáctico en la línea {t.lineno}, '
            f'token {t.type} con valor {t.value}')

    """


        

    #ademas debermos de diferenciar entre errores y errores tardios, por lo que crearemos una funcion que los separa
    #volcamos los avisos tardios al final, despues de los errores sintacticos
    def parse(self, tokens):
        self.errores = []
        self.errores_tardios = []
        self.errores_propios = False        #punto de deteccion de los nuevos errores propios, los que preveiamos
        resultado = super().parse(tokens)
        self.errores = self.errores + self.errores_tardios
        return resultado
    #con esto resolvemos test wrong y obtenemos 28/28 tests superados


                                    ###    grading    ###
    #vamos ahora con algunos tests de grading
    #vamos a resolver la gestion de errores, ya que diferenciamos entre dos tipos de errores:
    #-Test.wrong espera los mensajes de correcion en castellano y como sugerencia
    #-Grading exige el formato de COOL en inglés y con su linea establecida:  "fichero", line N: syntax error at or near TOKEN = valor
    #entonces haremos una unica funcion de rrores, diferenciando el tipo de error, y si ha salido previamente
    #ignoraremos la linea 394 

    #el primer cambio sera en parse para detectar lo que llamaremos "errores propios", los fallos que habiamos previsto
    #modificaremos la linea 414, vease el cambio:

    """def parse(self, tokens):
            self.errores = []
            self.errores_tardios = []
            self.errores_propios = False
            resultado = super().parse(tokens)
            self.errores = self.errores + self.errores_tardios
            return resultado
    """

    #ahora habra que activar estos erorres, que se producira cuando se detecten los errores previsotos, 
    #estos seran los de las caracteristicas separadas por "," en vez de ";" vease en la linea 360
    #añadimos self.errores_propios= True, para que se activen cuando se detecten esos tipos de errores


    #solo queda crear la funcion de errores definitiva
    def error(self, t):
        if t is None:                   # si no hubiera token devolvemos lo siguient
            if self.errores_propios:    # en castellano
                self.errores.append('Error sintactico: fin de fichero inesperado')
            else:                       #con la sintaxis de COOL
                self.errores.append(
                    f'"{self.nombre_fichero}", line 0: syntax error at or near EOF')
            return
        #apartir de este punto sabemos que el token si existe
        if self.errores_propios:        #en caso de que hayamos detectado previamente otros errores previos
            self.errores.append(
                f'Error sintáctico en la línea {t.lineno}, '
                f'token {t.type} con valor {t.value}')
        elif t.type == t.value:         #cuando tenemos el token literal
            self.errores.append(
                f'"{self.nombre_fichero}", line {t.lineno}: '
                f"syntax error at or near '{t.value}'")
        else:
            self.errores.append(        # si tenenmos el token sin nombre
                f'"{self.nombre_fichero}", line {t.lineno}: '
                f'syntax error at or near {t.type} = {t.value}')
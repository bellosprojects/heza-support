class HezaType:

    def __init__(self):
        pass

    def __iter__(self):
        yield self


class BaseType(HezaType):

    def __init__(self, type_name: str):
        self.type_name: str = type_name

    def __str__(self) -> str:
        return self.type_name

    def __repr__(self) -> str:
        return self.type_name

    def __hash__(self) -> int:
        return hash(("BaseType", self.type_name))

    def __eq__(self, other) -> bool:
        return isinstance(other, BaseType) and self.type_name == other.type_name

    def __iter__(self):
        yield self


class LiteralType(HezaType):

    def __init__(self, base_type: BaseType, literals):
        self.base_type: BaseType = base_type
        if isinstance(literals, (list, set, tuple, frozenset)):
            self.literals: frozenset = frozenset(literals)
        else:
            self.literals: frozenset = frozenset({literals})

    @property
    def literal(self):
        if len(self.literals) == 1:
            return next(iter(self.literals))
        return self.literals

    def __str__(self) -> str:
        vals = sorted(
            self.literals,
            key=lambda v: (type(v).__name__, str(v)),
        )
        joined = ", ".join(str(v) for v in vals)
        return f"{self.base_type}{{{joined}}}"

    def __repr__(self) -> str:
        return self.base_type.type_name

    def __hash__(self) -> int:
        return hash(("LiteralType", self.base_type.type_name, self.literals))

    def __eq__(self, other) -> bool:
        return (
            isinstance(other, LiteralType)
            and self.base_type.type_name == other.base_type.type_name
            and self.literals == other.literals
        )

    def __iter__(self):
        yield self


class TupleType(HezaType):

    def __init__(self, inner_types: list[HezaType]):
        self.inner_type: list[HezaType] = list(inner_types)

    def __str__(self) -> str:
        parts = []
        for t in self.inner_type:
            s = str(t)
            parts.append(s)
        return f"tuple<{', '.join(parts)}>"

    def __repr__(self) -> str:
        return "tuple"

    def __hash__(self) -> int:
        return hash(("TupleType", tuple(self.inner_type)))

    def __eq__(self, other) -> bool:
        return isinstance(other, TupleType) and self.inner_type == other.inner_type

    def __iter__(self):
        yield self


class SetType(HezaType):

    def __init__(self, inner_type: HezaType):
        self.inner_type: HezaType = inner_type

    def __str__(self) -> str:
        s = str(self.inner_type)
        return f"set<{s}>"

    def __repr__(self) -> str:
        return "set"

    def __hash__(self) -> int:
        return hash(("SetType", self.inner_type))

    def __eq__(self, other) -> bool:
        return isinstance(other, SetType) and self.inner_type == other.inner_type

    def __iter__(self):
        yield self


class ListType(HezaType):

    def __init__(self, inner_type: HezaType):
        self.inner_type: HezaType = inner_type

    def __str__(self) -> str:
        return f"list<{self.inner_type}>"

    def __repr__(self) -> str:
        return "list"

    def __hash__(self) -> int:
        return hash(("ListType", self.inner_type))

    def __eq__(self, other) -> bool:
        return isinstance(other, ListType) and self.inner_type == other.inner_type

    def __iter__(self):
        yield self


class ObjectType(HezaType):

    def __init__(self, object_name: str):
        self.object_name: str = object_name

    def __str__(self) -> str:
        return f"object<{self.object_name}>"

    def __repr__(self) -> str:
        return f"object<{self.object_name}>"

    def __hash__(self) -> int:
        return hash(("ObjectType", self.object_name))

    def __eq__(self, other) -> bool:
        return isinstance(other, ObjectType) and self.object_name == other.object_name

    def __iter__(self):
        yield self


class RefType(HezaType):

    def __init__(self, inner_type: HezaType):
        self.inner_type: HezaType = inner_type

    def __str__(self) -> str:
        return f"ref<{self.inner_type}>"

    def __repr__(self) -> str:
        return self.inner_type.__repr__()

    def __hash__(self) -> int:
        return hash(("RefType", self.inner_type))

    def __eq__(self, other) -> bool:
        return isinstance(other, RefType) and self.inner_type == other.inner_type

    def __iter__(self):
        yield self


class UnionType(HezaType):

    def __init__(self, posible_types: set[HezaType]):
        self.posible_types: set[HezaType] = self._simplify(set(posible_types))

    @staticmethod
    def _simplify(types: set[HezaType]) -> set[HezaType]:
        # 1. Aplanar uniones anidadas
        flat: set[HezaType] = set()
        for t in types:
            if isinstance(t, UnionType):
                flat |= t.posible_types
            else:
                flat.add(t)

        # 2. unknown / error absorben todo
        if any(isinstance(t, BaseType) and t.type_name == "unknown" for t in flat):
            return {BaseType("unknown")}
        if any(isinstance(t, BaseType) and t.type_name == "error" for t in flat):
            return {BaseType("error")}

        # 3. Agrupar literales por base
        literals_by_base: dict[str, set] = {}
        non_literals: set[HezaType] = set()
        for t in flat:
            if isinstance(t, LiteralType):
                literals_by_base.setdefault(t.base_type.type_name, set()).update(t.literals)
            else:
                non_literals.add(t)

        # 4. Bases presentes sin literales
        present_bases = {
            t.type_name for t in non_literals if isinstance(t, BaseType)
        }

        # 5. Reconstruir
        result = set(non_literals)
        for base_name, values in literals_by_base.items():
            if base_name in present_bases:
                continue
            base = next(
                (t for t in non_literals
                 if isinstance(t, BaseType) and t.type_name == base_name),
                None,
            )
            if base is None:
                base = BaseType(base_name)
            result.add(LiteralType(base, values))

        return result

    @staticmethod
    def _sort_key(t: HezaType):
        order = (BaseType, LiteralType, SetType, ListType, TupleType, ObjectType, RefType)
        try:
            idx = order.index(type(t))
        except ValueError:
            idx = 99
        return (idx, str(t))

    def __str__(self) -> str:
        ordered = sorted(self.posible_types, key=self._sort_key)
        return " | ".join(str(t) for t in ordered)

    def __repr__(self) -> str:
        return self.__str__()

    def __hash__(self) -> int:
        return hash(("UnionType", frozenset(self.posible_types)))

    def __eq__(self, other) -> bool:
        return isinstance(other, UnionType) and self.posible_types == other.posible_types

    def __iter__(self):
        for t in self.posible_types:
            yield t


def collapse(t: HezaType) -> HezaType:
    """Colapsa uniones de un solo elemento. Úsalo al devolver tipos al LSP."""
    if isinstance(t, UnionType) and len(t.posible_types) == 1:
        return next(iter(t.posible_types))
    return t
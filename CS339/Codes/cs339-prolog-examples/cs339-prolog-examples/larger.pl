larger(elephant, donkey).
larger(donkey, monkey).
is_larger(X, Y) :- larger(X, Y).
is_larger(X, Y) :- larger(X, Z), is_larger(Z, Y).

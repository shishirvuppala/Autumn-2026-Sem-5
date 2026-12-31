room(1). room(2). room(3). room(4). room(5).
hostel(A,K,M,N,P) :-
    room(A), room(K), room(M), room(N), room(P),
    A \= K, A \= M, A \= N, A \= P, K \= M, K \= N, K \= P, M \= N, M \= P, N \= P,
    A \= 5, K \= 1, M \= 1, M \= 5,
    not(adjacent(M, P)), not(adjacent(M, K)),
    N > K.
adjacent(X, Y) :- X =:= Y+1.
adjacent(X, Y) :- X =:= Y-1.

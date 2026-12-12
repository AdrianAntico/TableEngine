# data.table evaluates these names inside frames. They are not package objects.
utils::globalVariables(c(
  ".", ".GRP", ".I", ".N", ":=",
  "canon", "gid", "k", "node", "parent", "state", "v1", "v2"
))

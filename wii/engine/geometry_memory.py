"""Share immutable PCBRX geometry across Wii GLOB instances and GLOBSET clones.

Apply after the mesh and world patches. Rebuild the PCH and all objects when
enabling/disabling this patch. The loader fills vectors locally and transfers
their allocations to the mesh, without a second vertex or index copy.
"""
import re
from pathlib import Path


_HEADER = r"""
#include <memory>
#include <type_traits>
#include <utility>

// Each instance still owns its material pointers, transformations, animation
// weights, joints, WR state, and SUBGLOBI records. Only streams that are not
// modified after decoding are shared. A clone can outlive its source.
template<class T> class WiiMeshStream {
    using Data = std::vector<T>;
    std::shared_ptr<const Data> owner;
    static inline const Data noData{};
    const Data& view() const noexcept { return owner ? *owner : noData; }
public:
    WiiMeshStream& operator=(Data&& v) {
        if (v.empty()) owner.reset();
        else owner = std::make_shared<const Data>(std::move(v));
        return *this;
    }
    const auto& storage() const noexcept { return owner; }
    // The legacy CPU skinning probe makes its own writable pose copy.
    operator const Data&() const noexcept { return view(); }
    const T& operator[](std::size_t i) const noexcept { return (*owner)[i]; }
    const T* data() const noexcept { return owner ? owner->data() : nullptr; }
    std::size_t size() const noexcept { return owner ? owner->size() : 0; }
    bool empty() const noexcept { return !owner; }
    auto begin() const noexcept { return view().begin(); }
    auto end() const noexcept { return view().end(); }
    void swap(WiiMeshStream& other) noexcept { owner.swap(other.owner); }
};
static_assert(sizeof(WiiMeshStream<VERTICE>) <= sizeof(std::vector<VERTICE>));
static_assert(std::is_nothrow_copy_assignable_v<WiiMeshStream<VERTICE>>);
static_assert(std::is_same_v<decltype(std::declval<WiiMeshStream<VERTICE>&>()[0]),
                             const VERTICE&>);

"""


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError("Unexpected Wii geometry source at " + old)
    return s.replace(old, new)


def apply(name, buf):
    if name not in ("glob.h", "glob.cpp"):
        return buf
    s = buf.decode("utf-8-sig").replace("\r\n", "\n")
    if name == "glob.h":
        s = once(s, "struct SUBGLOB\n{", _HEADER + "struct SUBGLOB\n{")
        for field, typ in (("vertices", "VERTICE"), ("indices", "INDICE"),
                           ("poseDpos", "glm::vec4"), ("poseDnormal", "glm::vec4"),
                           ("edgePoints", "CELPOINT"), ("edgePoseDpos", "glm::vec4")):
            pattern = rf"std::vector\s*<{typ}>\s+{field};"
            s, count = re.subn(pattern, f"WiiMeshStream<{typ}> {field};", s)
            if count != 1:
                raise ValueError(f"Expected exactly one GLOB field for {field}")
    else:
        s = once(s, "subglob.vertices.resize(vertexCount);",
                 "std::vector<VERTICE> decodedVertices(vertexCount);")
        s = once(s, "VERTICE& vertex : subglob.vertices", "VERTICE& vertex : decodedVertices")
        s = once(s, "subglob.indices.resize(triangleCount);",
                 "std::vector<INDICE> decodedTriangles(triangleCount);")
        s = once(s, "INDICE& triangle : subglob.indices", "INDICE& triangle : decodedTriangles")
        weld = Path(__file__).with_name("weld.inc").read_text(encoding="utf8")
        sig = "void ReadWiiSubglob(SUBGLOB* dst,CBinaryInputStream* pbis)"
        s = once(s, sig, weld + "\nstatic void readSubmesh(SUBGLOB* dst,CBinaryInputStream* pbis,bool rigid)")
        s = once(s, "ReadWiiSubglob(&subglob,pbis);",
                 "readSubmesh(&subglob,pbis,!glob.poseCount&&!glob.pwrbg);")
        s = once(s, "void LoadGlobsetFromBrx(", sig + "{ readSubmesh(dst,pbis,false); }\n\nvoid LoadGlobsetFromBrx(")
        key = "subglob.indexCount=triangleCount*3u;"
        s = once(s, key, "if(rigid){reuseRigidVertices(decodedVertices,decodedTriangles);if(!subglob.cibnd)orderRigid(decodedVertices,decodedTriangles);}\n"
                 "    subglob.vertices = std::move(decodedVertices);\n"
                 "    subglob.indices = std::move(decodedTriangles);\n    " + key)
        pos = "            if (pglobset->aglob[i].asubglob.size() > 0)"
        for field in ("poseDpos", "poseDnormal"):
            local = "decoded_" + field
            s = once(s, f"glob.{field}.clear();", f"std::vector<glm::vec4> {local};")
            s = once(s, f"glob.{field}.reserve(glob.{field}.size() + deltaCount);",
                     f"{local}.reserve({local}.size() + deltaCount);")
            s = once(s, f"glob.{field}.push_back(", f"{local}.push_back(")
            s = once(s, pos, f"            glob.{field} = std::move({local});\n" + pos)
        # The edge streams are already moved out of the loader's temporary vectors.
        for token in ("glob.edgePoints = std::move(mergedEdgePoints);",
                      "glob.edgePoseDpos = std::move(mergedEdgePoseDpos);",
                      "inst.asubglob = base.asubglob;", "*pglobset = *pglobsetBase;"):
            if token not in s:
                raise ValueError("Unexpected GLOB copy path at " + token)
    return s.encode()

"""Local smoke test of audited REA-Video modules with network sockets blocked."""
import ctypes as C
from hashlib import file_digest, sha1
from importlib.util import find_spec
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

def restrict_network():
    sec = C.CDLL("libseccomp.so.2")
    sec.seccomp_init.argtypes,sec.seccomp_init.restype=[C.c_uint32],C.c_void_p
    sec.seccomp_syscall_resolve_name.argtypes,sec.seccomp_syscall_resolve_name.restype=[C.c_char_p],C.c_int
    sec.seccomp_rule_add.argtypes,sec.seccomp_rule_add.restype=[C.c_void_p,C.c_uint32,C.c_int,C.c_uint],C.c_int
    sec.seccomp_load.argtypes,sec.seccomp_load.restype=[C.c_void_p],C.c_int
    ctx=sec.seccomp_init(0x7fff0000)
    for name in (b"socket",b"connect",b"sendto",b"sendmsg",b"sendmmsg"):
        num=sec.seccomp_syscall_resolve_name(name)
        if num<0 or sec.seccomp_rule_add(ctx,0x00050001,num,0)!=0:
            raise RuntimeError("Cannot isolate analysis sockets")
    if sec.seccomp_load(ctx)!=0:
        raise RuntimeError("Cannot load network socket policy")
    import socket
    try:
        socket.socket()
    except PermissionError:
        pass
    else:
        raise RuntimeError("Sandbox permitted a network socket")


UPSTREAM_COMMIT = "70a0d5ea314329a617d493ab5b4c9eddcdd1365c"


def verify_upstream():
    entry = find_spec("rea_video")
    if entry is None or not entry.origin:
        raise ValueError("The reviewed REA checkout must be on the isolated PYTHONPATH")
    package = Path(entry.origin).resolve().parent
    root = package.parent

    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], timeout=15, text=True)

    if git("rev-parse", "HEAD").strip() != UPSTREAM_COMMIT:
        raise ValueError("Unreviewed REA checkout")
    expected = {}
    for row in git("ls-tree", "-r", UPSTREAM_COMMIT, "--", "rea_video").splitlines():
        meta,name = row.split("\t",1)
        mode,kind,digest = meta.split()
        if name.endswith(".py"):
            if mode not in {"100644","100755"} or kind!="blob":
                raise ValueError("Unsupported REA source file")
            expected[name] = digest
    actual = {path.relative_to(root).as_posix():path for path in package.rglob("*.py")}
    if actual.keys()!=expected.keys() or next(package.rglob("*.pyc"),None) is not None:
        raise ValueError("Unexpected modules or bytecode in REA checkout")
    for name,path in actual.items():
        if path.is_symlink() or not path.resolve().is_relative_to(package):
            raise ValueError("Unexpected REA source link")
        source = path.read_bytes()
        digest = sha1(f"blob {len(source)}\0".encode()+source,usedforsecurity=False).hexdigest()
        if digest!=expected[name]:
            raise ValueError("REA source differs from the reviewed commit")



def main(argv):
    restrict_network()
    verify_upstream()

    import cv2
    import numpy as np
    from rea_video.aspects import measure_shot
    from rea_video.features import collect_all_samples, shot_features
    from rea_video.i18n import set_lang
    from rea_video.media import video_info
    from rea_video.motion import motion_events, palette
    from rea_video.shots import build_track, detect_shots
    cv2.setNumThreads(1)
    set_lang("en")

    source, expected, output=argv
    source=Path(source).resolve(strict=True)
    output=Path(output)
    if source.suffix.lower() not in {".mp4", ".webm"} or not source.is_file() or source.stat().st_size > 240_000_000:
        raise ValueError("Use a permitted local MP4 or WebM excerpt of at most 240 MB")
    if output.exists() or output.suffix != ".json":
        raise ValueError("Choose a new JSON output file")
    with source.open("rb") as stream:
        digest=file_digest(stream,"sha256").hexdigest()
    if digest != expected:
        raise ValueError("Reviewed reference digest changed")
    start=perf_counter()
    info=video_info(source)
    if not 0 < info.duration <= 120 or not 1 <= info.fps <= 120:
        raise ValueError("The authorized excerpt must fit the bounded analysis timebase")
    track=build_track(str(source),info)
    shots=detect_shots(track)
    samples=collect_all_samples(str(source),info,shots,n_frames=7,n_motion=14)
    report=[]
    for shot in shots:
        sample=samples[shot.index]
        feature=shot_features(sample,info.fps)
        details={k:feature.get(k) for k in ("camera_traj","zoom_per_s","pan_px_per_s","pair_mad_median",
            "moving_pair_ratio","start_end_mad","dup_ratio","sign_flip_rate")}
        observed=measure_shot(sample.frames,{},feature,shot.duration)
        med=sample.frames[len(sample.frames)//2]
        signature=cv2.calcHist([cv2.cvtColor(med,cv2.COLOR_BGR2HSV)],[0,1,2],None,[12,4,4],[0,180,0,256,0,256])
        report.append({"shot":shot.to_dict(),"motion":details,
            "aspects":{k:observed[k]["measured"] for k in ("camera","framing","lighting","grade") if k in observed},
            "palette":palette(med,k=5),"hsv_signature":(signature.reshape(-1)/max(1,signature.sum())).tolist()})
    first=shots[0]
    motion=motion_events(source,info,first.start,min(4.4,first.duration),[])
    def safe(value):
        if isinstance(value,np.generic):return value.item()
        if isinstance(value,np.ndarray):return value.tolist()
        raise TypeError(type(value))
    result={"upstream_commit":UPSTREAM_COMMIT,"source_sha256":digest,
            "duration_s":round(track.n/info.fps,6),"fps":info.fps,"frames":track.n,"shots":report,
            "restricted_socket_policy_verified":True,"model_calls":0,"rendered_media":False,
            "animation_probe":{"shot_index":first.index,"method":"REA screen-space change candidates",
                              "result_fields":sorted(motion),"event_count":len(motion.get("events",[]))},
            "wall_seconds":round(perf_counter()-start,3)}
    with output.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False,default=safe)+'\n')
    print(result["frames"],len(shots),result["wall_seconds"])


if __name__ == "__main__":
    main(sys.argv[1:])

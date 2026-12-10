import struct
class Reader:
    def __init__(self,data,pos=0):self.data=data;self.pos=pos
    def take(self,n):
        v=self.data[self.pos:self.pos+n];assert len(v)==n;self.pos+=n;return v
    def u32(self):return struct.unpack('<I',self.take(4))[0]
    def string(self):
        n=struct.unpack('<i',self.take(4))[0]
        if n<0:return self.take(-n*2).decode('utf-16-le').rstrip('\0')
        return self.take(n).decode().rstrip('\0') if n else ''
    def properties(self):
        out={}
        while True:
            name=self.string()
            if name=='None':return out
            kind=self.string();size=self.u32();index=self.u32();sub=None
            if kind=='StructProperty':sub=self.string();self.take(16)
            elif kind in ('ArrayProperty','SetProperty','EnumProperty','ByteProperty'):sub=self.string()
            elif kind=='MapProperty':sub=(self.string(),self.string())
            elif kind=='BoolProperty':value=bool(self.take(1)[0])
            guid=self.take(1)[0]
            if guid:self.take(16)
            end=self.pos+size
            if kind=='BoolProperty':pass
            elif kind=='StructProperty':value=self.properties()
            elif kind in ('NameProperty','StrProperty','ObjectProperty','EnumProperty'):value=self.string()
            elif kind=='IntProperty':value=struct.unpack('<i',self.take(4))[0]
            elif kind=='FloatProperty':value=struct.unpack('<f',self.take(4))[0]
            elif kind=='MapProperty':
                removed=self.u32();assert removed==0;count=self.u32();value={}
                for _ in range(count):
                    k=self.string()
                    value[k]=self.properties() if sub[1]=='StructProperty' else self.string() if sub[1] in ('NameProperty','StrProperty','EnumProperty') else bool(self.take(1)[0]) if sub[1]=='BoolProperty' else self.u32()
            elif kind=='ArrayProperty':
                count=self.u32();value=[]
                if sub=='StructProperty':
                    self.string();assert self.string()=='StructProperty';self.take(8);self.string();self.take(17)
                    value=[self.properties() for _ in range(count)]
                elif sub in ('NameProperty','StrProperty'):value=[self.string() for _ in range(count)]
                else:value=self.take(end-self.pos).hex()
            else:value=self.take(size).hex()
            assert self.pos==end,(name,kind,self.pos,end)
            out[name]=value
